from datetime import datetime,date
import os
from flask import Blueprint, jsonify, request, current_app, g
import redis
import requests
from app import flask_bcrypt
from ..models.models import db, Student, Attendance
from sqlalchemy import select
from flask_jwt_extended import get_jwt, get_jwt_identity
from flask_jwt_extended import jwt_required

bp = Blueprint("attend_routes", __name__, url_prefix="/api/attend")


@bp.route("/enable", methods=["POST"])
@jwt_required()
def enable_attendance():

    if not request.is_json:
        return {"status": 400, "message": "bad request"}, 400

    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    class_name = request.json.get("class_code")

    print("in attend routes:", class_name)

    if role != "teacher":
        return {"status": "401", "message": "Action unauthorized"}, 401

    if class_name:
        r: redis.Redis = current_app.config["redis"]

        r.set(f"{class_name}:enable", 1)

        return {"status": "200", "message": f"attendance enabled for {class_name}"}

    else:
        return {"status": "400", "message": "class code not provided"}, 400


@bp.route("/disable", methods=["POST"])
@jwt_required()
def disable_attendance():

    if not request.is_json:
        return {"status": 400, "message": "bad request"}, 400

    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    class_name = request.json.get("class_code")

    if role != "teacher":
        return {"status": "401", "message": "Action unauthorized"}, 401

    if class_name:
        r: redis.Redis = current_app.config["redis"]

        r.set(f"{class_name}:enable", 0)

        return {"status": "200", "message": f"attendance disabled for {class_name}"}

    else:
        return {"status": "400", "message": "class code not provided"}, 400


@bp.route("/check", methods=["POST"])
@jwt_required()
def check_attendance():

    if not request.is_json:
        return {"status": 400, "message": "bad request"}, 400

    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    class_name = request.json.get("class_code")

    if role != "student":
        return {"status": "401", "message": "Action unauthorized"}, 401

    if class_name:
        r: redis.Redis = current_app.config["redis"]

        enabled = r.get(f"{class_name}:enable")

        return {"status": "200", "message": "got key", "enable": enabled}

    else:
        return {"status": "400", "message": "class code not provided"}, 400


@bp.route("/recent", methods=["POST"])
@jwt_required()
def get_attendees():

    if not request.is_json:
        return {"status": 400, "message": "bad request"}, 400

    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    class_name = request.json.get("class_code")

    if role != "teacher":
        return {"status": "401", "message": "Action unauthorized"}, 401

    today_start = datetime.combine(date.today(), datetime.min.time())
    today_end = datetime.combine(date.today(), datetime.max.time())

    if class_name:
        students_query = (
            db.session.query(Student.name)
            .join(Attendance, Student.student_id == Attendance.student_id)
            .filter(Attendance.class_id == class_name)
            .filter(Attendance.timestamp >= today_start)
            .filter(Attendance.timestamp <= today_end)
        )

        student_names = [name for name, in students_query.all()]

        return {
            "names": student_names,
            "status": 200,
            "message": "got student list",
        }, 200

    return {"status": 400, "message": "bad request"}, 400

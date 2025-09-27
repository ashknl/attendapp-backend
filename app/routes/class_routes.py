from flask import Blueprint, jsonify, request, current_app, g
from app import flask_bcrypt
from ..models.models import db, Class, Enrollment,Attendance
from sqlalchemy import select
from flask_jwt_extended import get_jwt, get_jwt_identity
from flask_jwt_extended import jwt_required

bp = Blueprint("class_routes", __name__, url_prefix="/api/class")

"""
create a class.
only available to users with teacher role.
Protected route
"""


@bp.route("/create", methods=["POST"])
@jwt_required()
def create_class():
    if not request.is_json:
        return {"status": 400, "message": "bad request"}, 400

    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    class_name = request.json.get("class_name")

    if role != "teacher":
        return {"status": "401", "message": "Action unauthorized"}, 401

    failed = False
    new_class = Class(class_name=class_name, teacher_id=identity)
    db.session.add(new_class)

    try:
        db.session.commit()

    except Exception as e:
        current_app.logger.error(e)
        failed = True

    class_code = new_class.class_id

    return (
        {
            "status": "200",
            "message": "successfully added class",
            "class_code": class_code,
        }
        if not failed
        else (
            jsonify({"status": "500", "message": "Some error occured"}),
            500,
        )
    )


"""
enroll a student to a class
only available to users with student role
Protected route
"""


@bp.route("/enroll", methods=["POST"])
@jwt_required()
def enroll_class():
    if not request.is_json:
        return {"status": 400, "message": "bad request"}, 400

    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    class_code = request.json.get("class_code")

    if role != "student":
        return {"status": "401", "message": "Action unauthorized"}, 401

    failed = False
    new_enroll = Enrollment(class_id=class_code, student_id=identity)
    db.session.add(new_enroll)

    try:
        db.session.commit()

    except Exception as e:
        current_app.logger.error(e)
        failed = True

    return (
        {
            "status": "200",
            "message": "successfully enrolled into class",
        }
        if not failed
        else (
            jsonify({"status": "500", "message": "Some error occured"}),
            500,
        )
    )


# get list of class codes. Only available to teacher
@bp.route("/classes", methods=["GET"])
@jwt_required()
def get_classes_teacher():
    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    if role != "teacher":
        return {"status": "401", "message": "Action unauthorized"}, 401

    statement = select(Class).where(Class.teacher_id == identity)

    classes_of_teacher = db.session.scalars(statement).all()

    if classes_of_teacher:
        payload = {}
        payload["count"] = len(classes_of_teacher)

        classes = []
        for cls in classes_of_teacher:
            class_obj = {"class_name": cls.class_name, "class_id": cls.class_id}
            classes.append(class_obj)

        payload["classes"] = classes
        payload["status"] = "200"
        payload["message"] = "found classes"

        return jsonify(payload), 200

    else:
        return {"status": "404", "message": "no classes found"}, 404


# get all classes enrolled by student. only available to student role
@bp.route("/enrollments", methods=["GET"])
@jwt_required()
def get_student_classes():
    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    if role != "student":
        return {"status": "401", "message": "Action unauthorized"}, 401

    statement = (
        select(Class.class_id, Class.class_name)
        .join(Enrollment, Class.class_id == Enrollment.class_id)
        .where(Enrollment.student_id == identity)
    )

    classes_of_student = db.session.execute(statement).all()

    if classes_of_student:
        payload = {}
        payload["count"] = len(classes_of_student)

        classes = []
        for cls in classes_of_student:
            class_obj = {"class_name": cls.class_name, "class_id": cls.class_id}
            classes.append(class_obj)

        payload["classes"] = classes
        payload["status"] = "200"
        payload["message"] = "found classes"

        return jsonify(payload), 200

    else:
        return {"status": "404", "message": "no classes found"}, 404

# mark a class as attended. Only available to student role
@bp.route("/attend", methods=["POST"])
@jwt_required()
def mark_student_attended():
    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    if role != "student":
        return {"status": "401", "message": "Action unauthorized"}, 401

    class_code = request.json.get("class_code")

    failed = False
    new_attend = Attendance(class_id=class_code, student_id=identity)
    db.session.add(new_attend)

    try:
        db.session.commit()

    except Exception as e:
        current_app.logger.error(e)
        failed = True

    return (
        {
            "status": "200",
            "message": "successfully marked class as attended",
        }
        if not failed
        else (
            jsonify({"status": "500", "message": "Some error occured"}),
            500,
        )
    )


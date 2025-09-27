from flask import Blueprint, jsonify, request, current_app
from app import flask_bcrypt
from ..models.models import db, Student, Teacher
from sqlalchemy import select
from flask_jwt_extended import create_access_token

bp = Blueprint("auth_routes", __name__, url_prefix="/api/auth")


@bp.route("/register", methods=["POST"])
def register_user():
    if not request.is_json:
        return {"status": 400, "message": "bad request"}, 400

    if request.method == "POST":
        data = request.json
        required_keys = {"name", "email", "role", "password"}

        if required_keys == set(data.keys()):
            password = data["password"]
            pw_hash = flask_bcrypt.generate_password_hash(password)
            name = data["name"]
            email = data["email"]
            role = data["role"]

            failed = False
            if role == "student":
                student = Student(name=name, email=email, password=pw_hash.decode())
                db.session.add(student)
            elif role == "teacher":
                teacher = Teacher(name=name, email=email, password=pw_hash.decode())
                db.session.add(teacher)
            try:
                db.session.commit()
            except Exception as e:
                current_app.logger.error(e)
                failed = True

            return (
                {"status": "200", "message": "successfully registered"}
                if not failed
                else (
                    jsonify({"status": "400", "message": "User already registered"}),
                    400,
                )
            )

        return {"status": 400, "message": "bad request"}, 400


@bp.route("/login", methods=["POST"])
def login_user():
    if not request.is_json:
        return {"status": 400, "message": "bad request"}, 400

    if request.method == "POST":
        data = request.json
        required_keys = {"email", "password", "role"}

        if required_keys == set(data.keys()):
            password = data["password"]
            email = data["email"]
            role = data["role"]
            user_password_hash = ""
            user = {}

            if role == "student":
                statement = select(Student).where(Student.email == email)
                found_student = db.session.scalars(statement).first()
                if found_student:
                    user["object"] = found_student
                    user["role"] = "student"
                    user["password_hash"] = found_student.password

                else:
                    return {"status": "404", "message": "no user found"}, 404

            if role == "teacher":
                statement = select(Teacher).where(Teacher.email == email)
                found_teacher = db.session.scalars(statement).first()
                if found_teacher:
                    user["password_hash"] = found_teacher.password
                    user["object"] = found_teacher
                    user["role"] = "teacher"

                else:
                    return {"status": "404", "message": "no user found"}, 404

            is_match = flask_bcrypt.check_password_hash(user["password_hash"], password)

            if is_match:
                user_id = (
                    user["object"].student_id
                    if user["role"] == "student"
                    else user["object"].teacher_id
                )

                user_role = user["role"]

                access_token = create_access_token(
                    user_id, additional_claims={"role": user_role}
                )

                return {"token": access_token}, 200

            else:
                return {
                    "status": "401",
                    "message": "Unauthorized. Invalid username/password",
                }, 401

        return {"status": 400, "message": "bad request"}, 400

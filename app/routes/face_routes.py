import os
from flask import Blueprint, jsonify, request, current_app, g
import requests
from app import flask_bcrypt
from ..models.models import db, Face
from sqlalchemy import select
from flask_jwt_extended import get_jwt, get_jwt_identity
from flask_jwt_extended import jwt_required

bp = Blueprint("face_routes", __name__, url_prefix="/api/face")

allowed_extensions = ["png", "jpg", "jpeg"]


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def file_exists_no_ext(folder_path, file_name):
    for item in os.listdir(folder_path):
        # Construct the full path
        full_path = os.path.join(folder_path, item)
        # Check if it's a file and the base name matches
        if os.path.isfile(full_path) and os.path.splitext(item)[0] == file_name:
            return item
    return False


@bp.route("/upload", methods=["POST"])
@jwt_required()
def upload_face_image():

    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    if role != "student":
        return {"status": "401", "message": "Action unauthorized"}, 401

    if "file" not in request.files:
        return {"status": "400", "message": "bad request. No image to upload"}, 400

    file = request.files["file"]
    print(file.filename)

    if file_exists_no_ext(current_app.config["UPLOAD_FOLDER"], identity):
        filename = file_exists_no_ext(current_app.config["UPLOAD_FOLDER"], identity)
        os.remove(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))

    if file.filename == " ":
        return {
            "status": "400",
            "message": "bad request. filename cannot be blank",
        }, 400

    if file and allowed_file(file.filename):
        try:
            new_filename = f"{identity}.{file.filename.rsplit(".", 1)[1].lower()}"
            file.save(os.path.join(current_app.config["UPLOAD_FOLDER"], new_filename))
            return {
                "status": 200,
                "message": "succesfully uploaded file",
                "filename": new_filename,
            }, 200

        except Exception as e:
            current_app.logger.error(e)
            return {"status": 500, "message": "some error occured"}, 500


@bp.route("/verify", methods=["POST"])
@jwt_required()
def verify_face_image():

    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    print(identity)

    if role != "student":
        return {"status": "401", "message": "Action unauthorized"}, 401

    if "file" not in request.files:
        return {"status": "400", "message": "bad request. No image to upload"}, 400

    file = request.files["file"]

    # check if user with identity has uploaded a face first
    if not file_exists_no_ext(current_app.config["UPLOAD_FOLDER"], identity):
        return {"status": "404", "message": "No verification image uploaded"}

    filename = file_exists_no_ext(current_app.config["UPLOAD_FOLDER"], identity)

    files = {
        "source_image": (file.filename, file.stream, file.content_type, file.headers),
        "target_image": open(
            os.path.join(current_app.config["UPLOAD_FOLDER"], filename), "rb"
        ),
    }

    r = requests.post(
        "http://localhost:8000/api/v1/verification/verify",
        headers={"x-api-key": os.environ.get("VERIFY_API_KEY")},
        files=files,
    )

    data = r.json()
    if "result" not in data:
        return {"status": "400", "message": "invalid image, try again"}, 401

    # get first result, get first face match and get its similarity
    similarity = data.get("result")[0].get("face_matches")[0].get("similarity")

    if similarity:
        return {
            "status": "200",
            "message": "Uploaded image succesfully",
            "similarity": similarity,
        }, 200


@bp.route("/isverified", methods=["GET"])
@jwt_required()
def is_face_image_present():

    claims = get_jwt()
    role = claims.get("role")
    identity = get_jwt_identity()

    print(identity)

    if role != "student":
        return {"status": "401", "message": "Action unauthorized"}, 401

    if not file_exists_no_ext(current_app.config["UPLOAD_FOLDER"], identity):
        return {"status": "404", "message": "No verification image uploaded"}
    else:
        return {"status": "200", "message": "Face image uploaded"}

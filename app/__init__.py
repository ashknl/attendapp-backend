from .config import Config
from flask import Flask
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from pprint import pprint
from .models import models
import redis

db = models.db


jwt = JWTManager()

flask_bcrypt = Bcrypt()


def create_app():
    app = Flask(__name__)

    # create config from object
    app.config.from_object(Config())

    app.logger.info("App configured with config:")
    pprint(vars(Config))

    # enable CORS
    CORS(app)
    # init sqlalchemy
    db.init_app(app)
    # flask bcrypt
    flask_bcrypt.init_app(app)

    # flask-jwt-extended
    jwt.init_app(app)

    # redis client
    r = redis.Redis(
        host="redis-17470.c264.ap-south-1-1.ec2.redns.redis-cloud.com",
        port=17470,
        decode_responses=True,
        username="default",
        password="eSzWAJFLlOf3PwAwVVVEHHMasgW1Pkch",
    )

    app.config["redis"] = r

    # create database
    with app.app_context():
        db.create_all()

    # healthcheck route
    @app.route("/healthcheck")
    def healthcheck():
        return {"version": 1, "status": "online"}

    from .routes import auth_routes, class_routes, face_routes,attend_routes

    app.register_blueprint(auth_routes.bp)
    app.register_blueprint(class_routes.bp)
    app.register_blueprint(face_routes.bp)
    app.register_blueprint(attend_routes.bp)

    return app

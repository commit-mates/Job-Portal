import os

from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from sqlalchemy import text
from werkzeug.exceptions import RequestEntityTooLarge
from gevent.pywsgi import WSGIServer

from config import Config
from extensions import db, jwt
from blueprints.auth_bp import auth_bp
from blueprints.jobs_bp import jobs_bp
from blueprints.applications_bp import applications_bp
from blueprints.dashboard_bp import dashboard_bp
from models.user import User


def create_app(test_config=None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    if app.config["APP_ENV"] == "production":
        required_values = (
            "SECRET_KEY",
            "JWT_SECRET_KEY",
            "DATABASE_URL",
            "FRONTEND_ORIGINS",
            "OBJECT_STORAGE_BUCKET",
            "OBJECT_STORAGE_ENDPOINT",
            "OBJECT_STORAGE_ACCESS_KEY",
            "OBJECT_STORAGE_SECRET_KEY",
        )
        missing_values = [
            key for key in required_values
            if not app.config.get(key)
            or app.config[key] == "dev-secret-key"
            or (key == "FRONTEND_ORIGINS" and app.config[key] == ["*"])
        ]
        if missing_values:
            raise RuntimeError(
                "Production configuration is missing required values for: "
                + ", ".join(missing_values)
            )
        if app.config["DEBUG"]:
            raise RuntimeError("DEBUG must be false in production.")

    if app.config.get("OBJECT_STORAGE_BUCKET"):
        required_storage_values = (
            "OBJECT_STORAGE_ENDPOINT",
            "OBJECT_STORAGE_ACCESS_KEY",
            "OBJECT_STORAGE_SECRET_KEY",
        )
        missing_storage_values = [
            key for key in required_storage_values if not app.config.get(key)
        ]
        if missing_storage_values:
            raise RuntimeError(
                "Object storage configuration is incomplete: "
                + ", ".join(missing_storage_values)
            )

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["FRONTEND_ORIGINS"]}},
        allow_headers=["Authorization", "Content-Type"],
        methods=["DELETE", "GET", "OPTIONS", "POST", "PUT"],
    )

    db.init_app(app)
    jwt.init_app(app)

    @jwt.token_in_blocklist_loader
    def is_session_revoked(jwt_header, jwt_payload):
        """Reject old tokens, including tokens issued before session versioning existed."""
        identity = jwt_payload.get("sub")
        user = db.session.get(User, int(identity)) if identity and str(identity).isdigit() else None
        token_version = jwt_payload.get("session_version")
        return user is None or token_version is None or token_version != user.session_version

    app.register_blueprint(auth_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(applications_bp)
    app.register_blueprint(dashboard_bp)

    @app.get("/api/health")
    def health_check():
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok"}), 200

    @app.errorhandler(RequestEntityTooLarge)
    def handle_large_upload(_error):
        return jsonify({"error": "The upload is too large. Resume files must be 5 MB or smaller."}), 413

    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8051"))
    http_server = WSGIServer((host, port), app)
    http_server.serve_forever()

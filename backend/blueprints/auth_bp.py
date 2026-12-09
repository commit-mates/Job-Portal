from flask import Blueprint

from controllers.auth_controller import (
    current_user_profile,
    login_user,
    logout_user,
    register_user,
    update_user_profile,
)


auth_bp = Blueprint("auth_bp", __name__, url_prefix="/api/auth")

auth_bp.route("/register", methods=["POST"])(register_user)
auth_bp.route("/login", methods=["POST"])(login_user)
auth_bp.route("/me", methods=["GET"])(current_user_profile)
auth_bp.route("/profile", methods=["PUT"])(update_user_profile)
auth_bp.route("/logout", methods=["POST"])(logout_user)

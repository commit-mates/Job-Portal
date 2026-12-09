from flask import request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db
from models.user import User
from schemas.user_schema import UserSchema
from services.auth_service import AuthService


PROFILE_FIELDS = {
    "candidate": [
        "professional_title", "experience_years", "current_company", "skills",
        "location", "education", "linkedin_url", "bio", "phone",
    ],
    "recruiter": [
        "designation", "organization_name", "organization_website",
        "organization_industry", "organization_size", "organization_address",
        "organization_description", "phone",
    ],
}


def register_user():
    data = request.get_json(silent=True) or {}
    valid, error = UserSchema.validate_register(data)
    if not valid:
        return {"error": error}, 400

    role = (data.get("role") or "candidate").lower()
    if role not in {"candidate", "recruiter"}:
        return {"error": "Role must be either 'candidate' or 'recruiter'."}, 400

    valid_service, service_error = AuthService.validate_registration_payload(data)
    if not valid_service:
        return {"error": service_error}, 400

    email = str(data["email"]).strip().lower()
    if User.query.filter_by(email=email).first():
        return {"error": "User with this email already exists."}, 409

    user = User(
        name=str(data["name"]).strip(),
        email=email,
        password_hash=generate_password_hash(str(data["password"])),
        role=role,
    )
    db.session.add(user)
    db.session.commit()

    return {"message": "User registered successfully.", "user": user.to_dict()}, 201


def login_user():
    data = request.get_json(silent=True) or {}
    valid, error = UserSchema.validate_login(data)
    if not valid:
        return {"error": error}, 400

    email = str(data["email"]).strip().lower()
    password = str(data["password"])

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return {"error": "Invalid email or password."}, 401

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"session_version": user.session_version},
    )
    return {
        "message": "Login successful.",
        "token": access_token,
        "user": user.to_dict(),
    }, 200


@jwt_required()
def current_user_profile():
    current_user_id = int(get_jwt_identity())
    user = User.query.get_or_404(current_user_id)
    return {"user": user.to_dict()}, 200


@jwt_required()
def update_user_profile():
    current_user_id = int(get_jwt_identity())
    user = User.query.get_or_404(current_user_id)
    data = request.get_json(silent=True) or {}

    allowed_fields = PROFILE_FIELDS[user.role]
    for field in allowed_fields:
        if field in data:
            value = data[field]
            if isinstance(value, str):
                value = value.strip()
            setattr(user, field, value if value != "" else None)

    if user.role == "candidate":
        try:
            experience = user.experience_years
            if experience is None or not 0 <= float(experience) <= 60:
                raise ValueError
            user.experience_years = float(experience)
        except (TypeError, ValueError):
            return {"error": "Experience must be a number between 0 and 60 years."}, 400
        required = {
            "professional_title": user.professional_title,
            "skills": user.skills,
            "location": user.location,
        }
    else:
        required = {
            "organization_name": user.organization_name,
            "organization_industry": user.organization_industry,
            "organization_address": user.organization_address,
        }

    missing = [label.replace("_", " ") for label, value in required.items() if not value]
    if missing:
        return {"error": f"Please complete these required fields: {', '.join(missing)}."}, 400

    user.profile_completed = True
    db.session.commit()
    return {"message": "Profile saved successfully.", "user": user.to_dict()}, 200


@jwt_required()
def logout_user():
    """Invalidate every access token issued before this logout for the user."""
    current_user_id = int(get_jwt_identity())
    user = User.query.get_or_404(current_user_id)
    user.session_version += 1
    db.session.commit()
    return {"message": "You have been logged out successfully."}, 200

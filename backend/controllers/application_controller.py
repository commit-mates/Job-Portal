from pathlib import Path

from flask import current_app, request, send_file
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy.exc import IntegrityError

from extensions import db
from models.application import Application
from models.job import Job
from models.user import User
from services.application_service import ApplicationService


@jwt_required()
def apply_to_job(job_id):
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get_or_404(current_user_id)

    if current_user.role != "candidate":
        return {"error": "Only candidates can apply to jobs."}, 403

    job = Job.query.get_or_404(job_id)
    can_apply, error = ApplicationService.can_apply(job, current_user.id)
    if not can_apply:
        if error == "This job application deadline has passed.":
            return {"error": error}, 400
        return {"error": error}, 409

    resume = request.files.get("resume")
    valid, error = ApplicationService.validate_application_payload(request.form, resume)
    if not valid:
        return {"error": error}, 400

    storage_config = _storage_config()
    original_name, storage_name = ApplicationService.save_resume(
        resume, current_app.config["UPLOAD_FOLDER"], storage_config
    )
    extension = Path(original_name).suffix.lower()
    resume_mime_type = {
        ".pdf": "application/pdf",
        ".doc": "application/msword",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    }.get(extension, "application/octet-stream")
    skills_score, matched_skills, missing_skills = ApplicationService.calculate_skill_match(
        job.skills, request.form.get("relevant_skills", "")
    )
    try:
        years_experience = float(request.form.get("years_experience"))
        minimum_experience = job.min_experience_years
        experience_met = None if minimum_experience is None else years_experience >= minimum_experience

        application = Application(
            job_id=job.id,
            candidate_id=current_user.id,
            status="Applied",
            years_experience=years_experience,
            relevant_skills=request.form.get("relevant_skills", "").strip(),
            highest_qualification=request.form.get("highest_qualification", "").strip(),
            notice_period=request.form.get("notice_period", "").strip(),
            expected_salary=request.form.get("expected_salary", "").strip() or None,
            why_suitable=request.form.get("why_suitable", "").strip(),
            resume_original_filename=original_name,
            resume_storage_filename=storage_name,
            resume_mime_type=resume_mime_type,
            skills_match_score=skills_score,
            matched_skills=",".join(matched_skills),
            missing_skills=",".join(missing_skills),
            experience_requirement_met=experience_met,
        )
        db.session.add(application)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        ApplicationService.delete_resume(
            storage_name, current_app.config["UPLOAD_FOLDER"], storage_config
        )
        return {"error": "You have already applied to this job."}, 409
    except Exception:
        db.session.rollback()
        ApplicationService.delete_resume(
            storage_name, current_app.config["UPLOAD_FOLDER"], storage_config
        )
        raise

    return {"message": "Application submitted successfully.", "application": application.to_dict()}, 201


@jwt_required()
def get_my_applications():
    current_user_id = int(get_jwt_identity())
    applications = Application.query.filter_by(candidate_id=current_user_id).order_by(Application.applied_at.desc()).all()
    return {
        "applications": [
            {**application.to_dict(), "job": application.job.to_dict() if application.job else None}
            for application in applications
        ]
    }, 200


@jwt_required()
def get_job_applications(job_id):
    current_user_id = int(get_jwt_identity())
    job = Job.query.get_or_404(job_id)

    if job.recruiter_id != current_user_id:
        return {"error": "You can only view applications for your own jobs."}, 403

    applications = Application.query.filter_by(job_id=job.id).order_by(Application.applied_at.desc()).all()
    return {
        "applications": [
            {
                **application.to_dict(),
                "candidate": {
                    "id": application.candidate.id,
                    "name": application.candidate.name,
                    "email": application.candidate.email,
                },
            }
            for application in applications
        ]
    }, 200


@jwt_required()
def download_application_resume(application_id):
    current_user_id = int(get_jwt_identity())
    application = Application.query.get_or_404(application_id)
    current_user = User.query.get_or_404(current_user_id)

    is_candidate_owner = application.candidate_id == current_user_id
    is_job_recruiter = application.job.recruiter_id == current_user_id and current_user.role == "recruiter"
    if not (is_candidate_owner or is_job_recruiter):
        return {"error": "You are not authorized to access this resume."}, 403

    if not application.resume_storage_filename:
        return {"error": "Resume file not found."}, 404
    resume_file = ApplicationService.load_resume(
        application.resume_storage_filename,
        current_app.config["UPLOAD_FOLDER"],
        _storage_config(),
    )
    if resume_file is None:
        return {"error": "Resume file not found."}, 404

    return send_file(
        resume_file,
        as_attachment=True,
        download_name=application.resume_original_filename or "candidate-resume",
        mimetype=application.resume_mime_type or "application/octet-stream",
    )


def _storage_config():
    config = current_app.config
    if not config.get("OBJECT_STORAGE_BUCKET"):
        return None
    return {
        "bucket": config["OBJECT_STORAGE_BUCKET"],
        "endpoint": config["OBJECT_STORAGE_ENDPOINT"],
        "access_key": config["OBJECT_STORAGE_ACCESS_KEY"],
        "secret_key": config["OBJECT_STORAGE_SECRET_KEY"],
        "region": config["OBJECT_STORAGE_REGION"],
    }


@jwt_required()
def update_application_status(job_id, application_id):
    current_user_id = int(get_jwt_identity())
    job = Job.query.get_or_404(job_id)

    if job.recruiter_id != current_user_id:
        return {"error": "You can only update applications for your own jobs."}, 403

    application = Application.query.filter_by(id=application_id, job_id=job.id).first()
    if not application:
        return {"error": "Application not found for this job."}, 404

    data = request.get_json(silent=True) or {}
    valid, error = ApplicationService.validate_status(data.get("status"))
    if not valid:
        return {"error": error}, 400

    application.status = data["status"]
    db.session.commit()
    return {"message": "Application status updated successfully.", "application": application.to_dict()}, 200

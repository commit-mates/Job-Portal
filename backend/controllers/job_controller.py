from datetime import datetime

from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required

from extensions import db
from models.job import Job
from models.user import User
from services.job_service import JobService


@jwt_required()
def create_job():
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get_or_404(current_user_id)

    if current_user.role != "recruiter":
        return {"error": "Only recruiters can create jobs."}, 403

    data = request.get_json(silent=True) or {}
    valid, error = JobService.validate_job_payload(data)
    if not valid:
        return {"error": error}, 400

    try:
        deadline = datetime.fromisoformat(str(data["deadline"]))
    except ValueError:
        return {"error": "Deadline must be a valid ISO datetime string."}, 400

    try:
        min_experience = data.get("min_experience_years")
        min_experience = float(min_experience) if min_experience not in (None, "") else None
        if min_experience is not None and not 0 <= min_experience <= 60:
            raise ValueError
    except (TypeError, ValueError):
        return {"error": "Minimum experience must be a number between 0 and 60."}, 400

    duplicate = JobService.find_duplicate(data, current_user.id)
    if duplicate:
        return {"error": "A job with the same details already exists. Change at least one field other than the description."}, 409

    job = Job(
        recruiter_id=current_user.id,
        title=str(data["title"]).strip(),
        description=str(data["description"]).strip(),
        skills=str(data["skills"]).strip(),
        location=str(data["location"]).strip(),
        salary_range=data.get("salary_range"),
        min_experience_years=min_experience,
        deadline=deadline,
    )

    db.session.add(job)
    db.session.commit()
    return {"message": "Job created successfully.", "job": job.to_dict()}, 201


@jwt_required()
def list_jobs():
    current_user_id = int(get_jwt_identity())
    query = Job.query

    if request.args.get("mine") == "true":
        query = query.filter(Job.recruiter_id == current_user_id)

    title = request.args.get("title")
    location = request.args.get("location")
    skills = request.args.get("skills")
    query = JobService.apply_filters(query, title=title, location=location, skills=skills)

    if request.args.get("active") != "false":
        query = query.filter(Job.deadline >= datetime.utcnow())

    jobs = query.order_by(Job.created_at.desc()).all()
    return {"jobs": [job.to_dict() for job in jobs]}, 200


@jwt_required()
def get_job(job_id):
    job = Job.query.get_or_404(job_id)
    return {"job": job.to_dict()}, 200


@jwt_required()
def update_job(job_id):
    current_user_id = int(get_jwt_identity())
    job = Job.query.get_or_404(job_id)

    if job.recruiter_id != current_user_id:
        return {"error": "You can only update your own jobs."}, 403

    data = request.get_json(silent=True) or {}
    merged = {
        "title": data.get("title", job.title),
        "skills": data.get("skills", job.skills),
        "location": data.get("location", job.location),
        "salary_range": data.get("salary_range", job.salary_range),
        "min_experience_years": data.get("min_experience_years", job.min_experience_years),
        "deadline": data.get("deadline", job.deadline.isoformat() if job.deadline else None),
    }
    duplicate = JobService.find_duplicate(merged, job.recruiter_id, exclude_job_id=job.id)
    if duplicate:
        return {"error": "Another job with the same details already exists. Change at least one field other than the description."}, 409

    for key in ["title", "description", "skills", "location"]:
        if key in data and data[key]:
            setattr(job, key, str(data[key]).strip())
    if "salary_range" in data:
        job.salary_range = data["salary_range"]
    if "min_experience_years" in data:
        try:
            value = data["min_experience_years"]
            job.min_experience_years = float(value) if value not in (None, "") else None
            if job.min_experience_years is not None and not 0 <= job.min_experience_years <= 60:
                raise ValueError
        except (TypeError, ValueError):
            return {"error": "Minimum experience must be a number between 0 and 60."}, 400
    if "deadline" in data and data["deadline"]:
        try:
            job.deadline = datetime.fromisoformat(str(data["deadline"]))
        except ValueError:
            return {"error": "Deadline must be a valid ISO datetime string."}, 400

    db.session.commit()
    return {"message": "Job updated successfully.", "job": job.to_dict()}, 200


@jwt_required()
def delete_job(job_id):
    current_user_id = int(get_jwt_identity())
    job = Job.query.get_or_404(job_id)

    if job.recruiter_id != current_user_id:
        return {"error": "You can only delete your own jobs."}, 403

    db.session.delete(job)
    db.session.commit()
    return {"message": "Job deleted successfully."}, 200

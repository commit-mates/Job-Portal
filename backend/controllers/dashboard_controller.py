from flask_jwt_extended import get_jwt_identity, jwt_required

from models.application import Application
from models.job import Job
from models.user import User


@jwt_required()
def get_candidate_dashboard():
    current_user_id = int(get_jwt_identity())
    applications = Application.query.filter_by(candidate_id=current_user_id).all()
    breakdown = {}
    for application in applications:
        breakdown[application.status] = breakdown.get(application.status, 0) + 1

    return {
        "total_applications": len(applications),
        "status_breakdown": breakdown,
    }, 200


@jwt_required()
def get_recruiter_dashboard():
    current_user_id = int(get_jwt_identity())
    jobs = Job.query.filter_by(recruiter_id=current_user_id).all()
    total_applicants = 0
    status_breakdown = {}

    for job in jobs:
        total_applicants += len(job.applications)
        for application in job.applications:
            status_breakdown[application.status] = status_breakdown.get(application.status, 0) + 1

    return {
        "total_job_postings": len(jobs),
        "total_applicants": total_applicants,
        "status_breakdown": status_breakdown,
    }, 200

from flask import Blueprint

from controllers.job_controller import create_job, delete_job, get_job, list_jobs, update_job
from controllers.apna_controller import list_apna_jobs


jobs_bp = Blueprint("jobs_bp", __name__, url_prefix="/api/jobs")

jobs_bp.route("", methods=["GET"])(list_jobs)
jobs_bp.route("", methods=["POST"])(create_job)
jobs_bp.route("/<int:job_id>", methods=["GET"])(get_job)
jobs_bp.route("/<int:job_id>", methods=["PUT"])(update_job)
jobs_bp.route("/<int:job_id>", methods=["DELETE"])(delete_job)

jobs_bp.route("/external/apna", methods=["GET"])(list_apna_jobs)

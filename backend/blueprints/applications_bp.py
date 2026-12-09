from flask import Blueprint

from controllers.application_controller import (
    apply_to_job,
    download_application_resume,
    get_job_applications,
    get_my_applications,
    update_application_status,
)


applications_bp = Blueprint("applications_bp", __name__, url_prefix="/api/applications")

applications_bp.route("/job/<int:job_id>", methods=["POST"])(apply_to_job)
applications_bp.route("/my", methods=["GET"])(get_my_applications)
applications_bp.route("/job/<int:job_id>", methods=["GET"])(get_job_applications)
applications_bp.route("/<int:application_id>/resume", methods=["GET"])(download_application_resume)
applications_bp.route("/job/<int:job_id>/<int:application_id>", methods=["PUT"])(update_application_status)

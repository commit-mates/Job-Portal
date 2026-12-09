from flask import Blueprint

from controllers.dashboard_controller import get_candidate_dashboard, get_recruiter_dashboard


dashboard_bp = Blueprint("dashboard_bp", __name__, url_prefix="/api/dashboard")

dashboard_bp.route("/candidate", methods=["GET"])(get_candidate_dashboard)
dashboard_bp.route("/recruiter", methods=["GET"])(get_recruiter_dashboard)

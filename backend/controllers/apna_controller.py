"""Read-only proxy for Apna's public jobs feed."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from flask_jwt_extended import get_jwt_identity, jwt_required
from models.user import User

APNA_JOBS_URL = (
    "https://production.apna.co/user-profile-orchestrator/public/v1/jobs/"
    "?min_experience=0&page_size=25"
)


@jwt_required()
def list_apna_jobs():
    user = User.query.get(int(get_jwt_identity()))
    if not user or user.role != "candidate":
        return {"error": "Apna jobs are available to candidate accounts only."}, 403

    request = Request(
        APNA_JOBS_URL,
        headers={"Accept": "application/json", "User-Agent": "JobsPortal/1.0"},
        method="GET",
    )
    try:
        with urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return {"source": "apna", "data": payload}, 200
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
        return {
            "error": "Apna jobs are temporarily unavailable.",
            "details": str(error),
        }, 502

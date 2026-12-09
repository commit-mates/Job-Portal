from io import BytesIO

import pytest

from app import create_app
from extensions import db


@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "JWT_SECRET_KEY": "test-secret-key",
    })

    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def register_user(client, name, email, role="candidate"):
    return client.post(
        "/api/auth/register",
        json={
            "name": name,
            "email": email,
            "password": "secret123",
            "role": role,
        },
    )


def login(client, email):
    return client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": "secret123",
        },
    )


def test_recruiter_and_candidate_dashboard_endpoints(client):
    register_user(client, "Jane Recruiter", "jane@example.com", role="recruiter")
    register_user(client, "John Candidate", "john@example.com", role="candidate")

    recruiter_token = login(client, "jane@example.com").get_json()["token"]
    candidate_token = login(client, "john@example.com").get_json()["token"]

    recruiter_headers = {"Authorization": f"Bearer {recruiter_token}"}
    candidate_headers = {"Authorization": f"Bearer {candidate_token}"}

    recruiter_job = client.post(
        "/api/jobs",
        json={
            "title": "Python Developer",
            "description": "Work with Flask APIs.",
            "skills": "Python Flask",
            "location": "Chennai",
            "salary_range": "10L-15L",
            "deadline": "2027-12-31T00:00:00",
        },
        headers=recruiter_headers,
    )
    job_id = recruiter_job.get_json()["job"]["id"]

    apply_response = client.post(
        f"/api/applications/job/{job_id}",
        data={
            "years_experience": "3",
            "relevant_skills": "Python, Flask",
            "highest_qualification": "BSc",
            "notice_period": "Immediate",
            "why_suitable": "I have relevant experience.",
            "resume": (BytesIO(b"%PDF-1.4\nResume"), "resume.pdf"),
        },
        headers=candidate_headers,
        content_type="multipart/form-data",
    )
    assert apply_response.status_code == 201

    status_response = client.put(
        f"/api/applications/job/{job_id}/{apply_response.get_json()['application']['id']}",
        json={"status": "Shortlisted"},
        headers=recruiter_headers,
    )
    assert status_response.status_code == 200

    recruiter_dashboard = client.get("/api/dashboard/recruiter", headers=recruiter_headers)
    assert recruiter_dashboard.status_code == 200
    recruiter_data = recruiter_dashboard.get_json()
    assert recruiter_data["total_job_postings"] == 1
    assert recruiter_data["total_applicants"] == 1

    candidate_dashboard = client.get("/api/dashboard/candidate", headers=candidate_headers)
    assert candidate_dashboard.status_code == 200
    candidate_data = candidate_dashboard.get_json()
    assert candidate_data["total_applications"] == 1
    assert candidate_data["status_breakdown"]["Shortlisted"] == 1

import pytest
from io import BytesIO
from werkzeug.datastructures import FileStorage

from app import create_app
from extensions import db
from services.application_service import ApplicationService


@pytest.fixture
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "JWT_SECRET_KEY": "test-secret-key",
        "UPLOAD_FOLDER": str(tmp_path),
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


def test_health_endpoint_checks_database(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_resume_object_storage_round_trip(monkeypatch, tmp_path):
    objects = {}

    class FakeStorage:
        def upload_fileobj(self, stream, bucket, key):
            objects[(bucket, key)] = stream.read()

        def get_object(self, Bucket, Key):
            return {"Body": BytesIO(objects[(Bucket, Key)])}

        def delete_object(self, Bucket, Key):
            objects.pop((Bucket, Key))

    storage = FakeStorage()
    monkeypatch.setattr(ApplicationService, "_s3_client", lambda _config: storage)
    config = {"bucket": "private-resumes"}
    resume = FileStorage(stream=BytesIO(b"%PDF-1.7\nresume"), filename="resume.pdf")

    original_name, storage_name = ApplicationService.save_resume(
        resume, tmp_path, config
    )
    saved_resume = ApplicationService.load_resume(storage_name, tmp_path, config)

    assert original_name == "resume.pdf"
    assert saved_resume.read() == b"%PDF-1.7\nresume"

    ApplicationService.delete_resume(storage_name, tmp_path, config)
    assert ("private-resumes", storage_name) not in objects


def test_candidate_can_apply_once_and_recruiter_can_update_status(client):
    register_user(client, "Jane Recruiter", "jane@example.com", role="recruiter")
    register_user(client, "John Candidate", "john@example.com", role="candidate")

    recruiter_login = login(client, "jane@example.com")
    candidate_login = login(client, "john@example.com")

    recruiter_headers = {"Authorization": f"Bearer {recruiter_login.get_json()['token']}"}
    candidate_headers = {"Authorization": f"Bearer {candidate_login.get_json()['token']}"}

    job_response = client.post(
        "/api/jobs",
        json={
            "title": "Python Developer",
            "description": "Work with Flask APIs.",
            "skills": "Python, Flask, SQL",
            "location": "Chennai",
            "salary_range": "10L-15L",
            "min_experience_years": 2,
            "deadline": "2027-12-31T00:00:00",
        },
        headers=recruiter_headers,
    )
    job_id = job_response.get_json()["job"]["id"]

    apply_response = client.post(
        f"/api/applications/job/{job_id}",
        data={
            "years_experience": "3",
            "relevant_skills": "Python, Flask, SQL",
            "highest_qualification": "MCA",
            "notice_period": "30 days",
            "expected_salary": "8 LPA",
            "why_suitable": "I have built Flask APIs and database-backed applications.",
            "resume": (BytesIO(b"%PDF-1.7\nTest resume content"), "john-resume.pdf"),
        },
        headers=candidate_headers,
        content_type="multipart/form-data",
    )
    assert apply_response.status_code == 201
    application_id = apply_response.get_json()["application"]["id"]

    duplicate_response = client.post(f"/api/applications/job/{job_id}", headers=candidate_headers)
    assert duplicate_response.status_code == 409

    applicants_response = client.get(f"/api/applications/job/{job_id}", headers=recruiter_headers)
    assert applicants_response.status_code == 200
    applicant = applicants_response.get_json()["applications"][0]
    assert applicant["candidate"] == {
        "id": applicant["candidate_id"],
        "name": "John Candidate",
        "email": "john@example.com",
    }
    assert applicant["years_experience"] == 3
    assert applicant["highest_qualification"] == "MCA"
    assert applicant["notice_period"] == "30 days"
    assert applicant["relevant_skills"] == "Python, Flask, SQL"
    assert applicant["skills_match_score"] == 100
    assert applicant["experience_requirement_met"] is True
    assert applicant["minimum_experience_years"] == 2
    assert applicant["resume_available"] is True

    resume_response = client.get(
        f"/api/applications/{application_id}/resume",
        headers=recruiter_headers,
    )
    assert resume_response.status_code == 200
    assert resume_response.data.startswith(b"%PDF-")

    status_response = client.put(
        f"/api/applications/job/{job_id}/{application_id}",
        json={"status": "Shortlisted"},
        headers=recruiter_headers,
    )
    assert status_response.status_code == 200
    assert status_response.get_json()["application"]["status"] == "Shortlisted"

    my_apps = client.get("/api/applications/my", headers=candidate_headers)
    assert my_apps.status_code == 200
    assert my_apps.get_json()["applications"][0]["status"] == "Shortlisted"
    assert my_apps.get_json()["applications"][0]["why_suitable"].startswith("I have built")


def test_application_requires_resume_and_screening_answers(client):
    register_user(client, "Role Owner", "owner@example.com", role="recruiter")
    register_user(client, "Candidate User", "candidate@example.com")
    recruiter_token = login(client, "owner@example.com").get_json()["token"]
    candidate_token = login(client, "candidate@example.com").get_json()["token"]
    recruiter_headers = {"Authorization": f"Bearer {recruiter_token}"}
    candidate_headers = {"Authorization": f"Bearer {candidate_token}"}

    job_response = client.post(
        "/api/jobs",
        json={
            "title": "Data Engineer",
            "description": "Build data pipelines.",
            "skills": "Python, PySpark, SQL",
            "location": "Chennai",
            "deadline": "2027-12-31T00:00:00",
        },
        headers=recruiter_headers,
    )
    job_id = job_response.get_json()["job"]["id"]

    response = client.post(
        f"/api/applications/job/{job_id}",
        data={
            "years_experience": "2",
            "relevant_skills": "Python",
            "highest_qualification": "MCA",
            "notice_period": "30 days",
            "why_suitable": "I have relevant experience.",
        },
        headers=candidate_headers,
    )
    assert response.status_code == 400
    assert "resume" in response.get_json()["error"].lower()


def test_resume_download_is_restricted_to_candidate_and_job_recruiter(client):
    register_user(client, "Job Owner", "jobowner@example.com", role="recruiter")
    register_user(client, "Candidate", "candidate2@example.com")
    register_user(client, "Other Recruiter", "other@example.com", role="recruiter")
    owner_token = login(client, "jobowner@example.com").get_json()["token"]
    candidate_token = login(client, "candidate2@example.com").get_json()["token"]
    other_token = login(client, "other@example.com").get_json()["token"]
    owner_headers = {"Authorization": f"Bearer {owner_token}"}
    candidate_headers = {"Authorization": f"Bearer {candidate_token}"}
    other_headers = {"Authorization": f"Bearer {other_token}"}

    job_id = client.post(
        "/api/jobs",
        json={"title": "Analyst", "description": "Analyze", "skills": "SQL", "location": "Remote", "deadline": "2027-12-31T00:00:00"},
        headers=owner_headers,
    ).get_json()["job"]["id"]
    application_id = client.post(
        f"/api/applications/job/{job_id}",
        data={
            "years_experience": "1",
            "relevant_skills": "SQL",
            "highest_qualification": "BSc",
            "notice_period": "Immediate",
            "why_suitable": "I know SQL.",
            "resume": (BytesIO(b"%PDF-1.4\nResume"), "resume.pdf"),
        },
        headers=candidate_headers,
        content_type="multipart/form-data",
    ).get_json()["application"]["id"]

    assert client.get(f"/api/applications/{application_id}/resume", headers=other_headers).status_code == 403
    assert client.get(f"/api/applications/{application_id}/resume", headers=candidate_headers).status_code == 200

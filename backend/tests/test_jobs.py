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


def test_recruiter_can_create_and_update_job_and_filter_jobs(client):
    register_user(client, "Jane Recruiter", "jane@example.com", role="recruiter")
    recruiter_login = login(client, "jane@example.com")
    token = recruiter_login.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    python_job = client.post(
        "/api/jobs",
        json={
            "title": "Python Developer",
            "description": "Build backend APIs in Flask.",
            "skills": "Python Flask SQLAlchemy",
            "location": "Bangalore",
            "salary_range": "10L-15L",
            "deadline": "2027-12-31T00:00:00",
        },
        headers=headers,
    )
    java_job = client.post(
        "/api/jobs",
        json={
            "title": "Java Developer",
            "description": "Build enterprise Java applications.",
            "skills": "Java Spring Boot",
            "location": "Pune",
            "salary_range": "12L-18L",
            "deadline": "2027-12-31T00:00:00",
        },
        headers=headers,
    )

    assert python_job.status_code == 201
    assert java_job.status_code == 201

    python_id = python_job.get_json()["job"]["id"]

    response = client.get("/api/jobs?title=Python", headers=headers)
    assert response.status_code == 200
    data = response.get_json()["jobs"]
    assert len(data) == 1
    assert data[0]["id"] == python_id

    response = client.get("/api/jobs?location=Bangalore", headers=headers)
    assert response.status_code == 200
    data = response.get_json()["jobs"]
    assert len(data) == 1
    assert data[0]["id"] == python_id

    response = client.get("/api/jobs?skills=Flask", headers=headers)
    assert response.status_code == 200
    data = response.get_json()["jobs"]
    assert len(data) == 1
    assert data[0]["id"] == python_id

    update_response = client.put(
        f"/api/jobs/{python_id}",
        json={
            "title": "Senior Python Developer",
            "salary_range": "12L-18L",
        },
        headers=headers,
    )
    assert update_response.status_code == 200
    payload = update_response.get_json()
    assert payload["job"]["title"] == "Senior Python Developer"


def test_candidate_cannot_delete_someone_elses_job(client):
    register_user(client, "Jane Recruiter", "jane@example.com", role="recruiter")
    register_user(client, "John Candidate", "john@example.com", role="candidate")

    recruiter_login = login(client, "jane@example.com")
    candidate_login = login(client, "john@example.com")

    recruiter_headers = {"Authorization": f"Bearer {recruiter_login.get_json()['token']}"}
    candidate_headers = {"Authorization": f"Bearer {candidate_login.get_json()['token']}"}

    created = client.post(
        "/api/jobs",
        json={
            "title": "Frontend Developer",
            "description": "Create UI with React.",
            "skills": "React CSS JavaScript",
            "location": "Hyderabad",
            "deadline": "2027-12-31T00:00:00",
        },
        headers=recruiter_headers,
    )
    job_id = created.get_json()["job"]["id"]

    response = client.delete(f"/api/jobs/{job_id}", headers=candidate_headers)
    assert response.status_code == 403


def test_duplicate_jobs_ignore_description_but_allow_different_location(client):
    register_user(client, "Jane Recruiter", "jane@example.com", role="recruiter")
    token = login(client, "jane@example.com").get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    base = {
        "title": "Data Engineer",
        "description": "First description",
        "skills": "Python, SQL, Spark",
        "location": "Chennai",
        "salary_range": "10-15 LPA",
        "min_experience_years": 2,
        "deadline": "2027-12-31T00:00:00",
    }
    first = client.post("/api/jobs", json=base, headers=headers)
    assert first.status_code == 201

    changed_description = {**base, "description": "A completely different description"}
    duplicate = client.post("/api/jobs", json=changed_description, headers=headers)
    assert duplicate.status_code == 409

    different_location = {**base, "location": "Bangalore"}
    allowed = client.post("/api/jobs", json=different_location, headers=headers)
    assert allowed.status_code == 201


def test_recruiter_can_delete_own_job(client):
    register_user(client, "Jane Recruiter", "jane@example.com", role="recruiter")
    token = login(client, "jane@example.com").get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    created = client.post("/api/jobs", json={
        "title": "QA Engineer", "description": "Test software", "skills": "QA, Selenium",
        "location": "Remote", "deadline": "2027-12-31T00:00:00",
    }, headers=headers)
    job_id = created.get_json()["job"]["id"]
    deleted = client.delete(f"/api/jobs/{job_id}", headers=headers)
    assert deleted.status_code == 200
    assert client.get(f"/api/jobs/{job_id}", headers=headers).status_code == 404

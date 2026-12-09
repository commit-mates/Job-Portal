import pytest

from app import create_app
from extensions import db
from models.user import User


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


def test_register_and_login_user(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Alice Candidate",
            "email": "alice@example.com",
            "password": "secret123",
            "role": "candidate",
        },
    )

    assert response.status_code == 201
    payload = response.get_json()
    assert payload["user"]["email"] == "alice@example.com"

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "alice@example.com",
            "password": "secret123",
        },
    )

    assert login_response.status_code == 200
    token_payload = login_response.get_json()
    assert "token" in token_payload
    assert token_payload["user"]["role"] == "candidate"


def test_register_rejects_duplicate_email(client):
    first = client.post(
        "/api/auth/register",
        json={
            "name": "Alice Candidate",
            "email": "alice@example.com",
            "password": "secret123",
            "role": "candidate",
        },
    )
    assert first.status_code == 201

    second = client.post(
        "/api/auth/register",
        json={
            "name": "Alice Duplicate",
            "email": "alice@example.com",
            "password": "anotherpass",
            "role": "candidate",
        },
    )

    assert second.status_code == 409


def test_login_rejects_invalid_credentials(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "missing@example.com",
            "password": "wrongpass",
        },
    )

    assert response.status_code == 401


def test_candidate_profile_completion_and_edit(client):
    client.post(
        "/api/auth/register",
        json={"name": "Sam Candidate", "email": "sam@example.com", "password": "secret123", "role": "candidate"},
    )
    login = client.post("/api/auth/login", json={"email": "sam@example.com", "password": "secret123"})
    token = login.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    assert login.get_json()["user"]["profile_completed"] is False
    incomplete = client.put("/api/auth/profile", headers=headers, json={"professional_title": "Data Engineer"})
    assert incomplete.status_code == 400

    saved = client.put(
        "/api/auth/profile",
        headers=headers,
        json={
            "professional_title": "Data Engineer",
            "experience_years": 2.5,
            "current_company": "Example Ltd",
            "skills": "Python, SQL, PySpark",
            "location": "Chennai",
        },
    )
    assert saved.status_code == 200
    assert saved.get_json()["user"]["profile_completed"] is True

    edited = client.put("/api/auth/profile", headers=headers, json={"location": "Bengaluru"})
    assert edited.status_code == 200
    assert edited.get_json()["user"]["location"] == "Bengaluru"


def test_recruiter_profile_completion(client):
    client.post(
        "/api/auth/register",
        json={"name": "Rita Recruiter", "email": "rita@example.com", "password": "secret123", "role": "recruiter"},
    )
    login = client.post("/api/auth/login", json={"email": "rita@example.com", "password": "secret123"})
    headers = {"Authorization": f"Bearer {login.get_json()['token']}"}
    saved = client.put(
        "/api/auth/profile",
        headers=headers,
        json={
            "organization_name": "Northstar Technologies",
            "organization_industry": "Information Technology",
            "organization_address": "Chennai, Tamil Nadu",
            "designation": "Talent Acquisition Manager",
        },
    )
    assert saved.status_code == 200
    assert saved.get_json()["user"]["profile_completed"] is True

    edited = client.put(
        "/api/auth/profile",
        headers=headers,
        json={"organization_address": "Bengaluru, Karnataka"},
    )
    assert edited.status_code == 200
    assert edited.get_json()["user"]["organization_address"] == "Bengaluru, Karnataka"


def test_logout_revokes_existing_session(client):
    client.post(
        "/api/auth/register",
        json={"name": "Logout Candidate", "email": "logout@example.com", "password": "secret123", "role": "candidate"},
    )
    first_login = client.post("/api/auth/login", json={"email": "logout@example.com", "password": "secret123"})
    second_login = client.post("/api/auth/login", json={"email": "logout@example.com", "password": "secret123"})
    first_headers = {"Authorization": f"Bearer {first_login.get_json()['token']}"}
    second_headers = {"Authorization": f"Bearer {second_login.get_json()['token']}"}

    assert client.get("/api/auth/me", headers=first_headers).status_code == 200
    assert client.get("/api/auth/me", headers=second_headers).status_code == 200
    assert client.post("/api/auth/logout", headers=first_headers).status_code == 200
    # Logging out in one browser invalidates all sessions for this account.
    assert client.get("/api/auth/me", headers=first_headers).status_code == 401
    assert client.get("/api/auth/me", headers=second_headers).status_code == 401

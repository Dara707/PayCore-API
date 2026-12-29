
import uuid


def test_register_user(client):
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"

    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test User",
            "email": email,
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == email
    assert response.json()["full_name"] == "Test User"


def test_register_duplicate_email(client):
    email = f"duplicate_{uuid.uuid4().hex[:8]}@example.com"

    payload = {
        "full_name": "Test User",
        "email": email,
        "password": "TestPassword123"
    }

    first_response = client.post("/auth/register", json=payload)
    second_response = client.post("/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_login_user(client):
    email = f"login_{uuid.uuid4().hex[:8]}@example.com"

    client.post(
        "/auth/register",
        json={
            "full_name": "Login Test",
            "email": email,
            "password": "TestPassword123"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    email = f"wrong_{uuid.uuid4().hex[:8]}@example.com"

    client.post(
        "/auth/register",
        json={
            "full_name": "Wrong Password Test",
            "email": email,
            "password": "TestPassword123"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401

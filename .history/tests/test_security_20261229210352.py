
import uuid


def test_access_protected_endpoint_with_token(client):
    email = f"auth_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPassword123"

    client.post(
        "/auth/register",
        json={
            "full_name": "Auth Test",
            "email": email,
            "password": password
        }
    )

    login_response = client.post(
        "/auth/login",
        json={"email": email, "password": password}
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/wallets/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert "id" in response.json()
    
    assert "wallet_id" in response.json()
    assert "user_id" in response.json()


def test_access_protected_endpoint_without_token(client):
    response = client.get("/wallets/me")

    assert response.status_code == 403


def test_access_protected_endpoint_with_invalid_token(client):
    response = client.get(
        "/wallets/me",
        headers={"Authorization": "Bearer invalid.token.here"}
    )

    assert response.status_code == 401

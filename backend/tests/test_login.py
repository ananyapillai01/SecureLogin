def test_login_success(client):
    client.post(
        "/api/auth/register",
        json={
            "email": "login@example.com",
            "password": "SecureTestPass123!",
        },
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "login@example.com",
            "password": "SecureTestPass123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["email"] == "login@example.com"
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_login_wrong_password(client):
    client.post(
        "/api/auth/register",
        json={
            "email": "login@example.com",
            "password": "SecureTestPass123!",
        },
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "login@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


def test_login_nonexistent_email(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "SecureTestPass123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."

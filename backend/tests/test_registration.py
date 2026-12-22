from app.core.security import hash_password, verify_password


def test_register_user_success(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "password": "SecureTestPass123!",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"
    assert response.json()["is_active"] is True
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_duplicate_email_rejected(client):
    payload = {
        "email": "test@example.com",
        "password": "SecureTestPass123!",
    }

    first_response = client.post("/api/auth/register", json=payload)
    second_response = client.post("/api/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_email_is_normalized(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "TEST@EXAMPLE.COM",
            "password": "SecureTestPass123!",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"


def test_invalid_email_rejected(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "not-an-email",
            "password": "SecureTestPass123!",
        },
    )

    assert response.status_code == 422


def test_short_password_rejected(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "password": "short",
        },
    )

    assert response.status_code == 422


def test_password_hashing():
    password = "SecureTestPass123!"
    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2id$")
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword123!", hashed) is False

def test_login_rate_limit(client):
    payload = {
        "email": "unknown@example.com",
        "password": "WrongPassword123!",
    }

    for attempt in range(5):
        response = client.post(
            "/api/auth/login",
            json=payload,
        )
        assert response.status_code == 401, (
            f"Attempt {attempt + 1} returned {response.status_code}"
        )

    response = client.post(
        "/api/auth/login",
        json=payload,
    )

    assert response.status_code == 429

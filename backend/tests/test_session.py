
from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.session import Base
from app.models.user import User
from app.models.user_session import UserSession
from app.services.session_service import (
    get_active_session,
    get_session_user,
    hash_session_token,
)


def test_me_requires_authentication(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_session_lifecycle(client):
    # Register a user
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "session@example.com",
            "password": "SecureTestPass123!",
        },
    )

    assert register_response.status_code == 201

    # Login and establish a session
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "session@example.com",
            "password": "SecureTestPass123!",
        },
    )

    assert login_response.status_code == 200
    assert login_response.json()["email"] == "session@example.com"

    # Verify session cookie attributes
    cookie_header = login_response.headers["set-cookie"]

    assert "securelogin_session=" in cookie_header
    assert "httponly" in cookie_header.lower()
    assert "samesite=lax" in cookie_header.lower()

    # Ensure the session token is not exposed in the response body
    assert "securelogin_session" not in login_response.text

    # Access the protected profile endpoint
    me_response = client.get("/api/auth/me")

    assert me_response.status_code == 200
    assert me_response.json()["email"] == "session@example.com"

    # Logout
    logout_response = client.post("/api/auth/logout")

    assert logout_response.status_code == 200
    assert logout_response.json()["message"] == "Successfully logged out."

    # Verify that the old session is invalidated
    after_logout_response = client.get("/api/auth/me")

    assert after_logout_response.status_code == 401


def test_expired_session_is_rejected_and_deleted():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()

    try:
        user = User(
            email="expired@example.com",
            password_hash="test_hash",
            is_active=True,
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        token = "test-expired-session-token"

        expired_session = UserSession(
            token_hash=hash_session_token(token),
            user_id=user.id,
            expires_at=datetime.now(timezone.utc)
            - timedelta(minutes=1),
        )

        db.add(expired_session)
        db.commit()

        result = get_active_session(db, token)

        assert result is None

        remaining_session = (
            db.query(UserSession)
            .filter(
                UserSession.token_hash == hash_session_token(token)
            )
            .first()
        )

        assert remaining_session is None

    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


def test_inactive_user_session_is_rejected_and_deleted():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()

    try:
        user = User(
            email="inactive@example.com",
            password_hash="test_hash",
            is_active=False,
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        token = "inactive-user-session-token"

        session = UserSession(
            token_hash=hash_session_token(token),
            user_id=user.id,
            expires_at=datetime.now(timezone.utc)
            + timedelta(hours=1),
        )

        db.add(session)
        db.commit()

        result = get_session_user(db, token)

        assert result is None

        remaining_session = (
            db.query(UserSession)
            .filter(
                UserSession.token_hash == hash_session_token(token)
            )
            .first()
        )

        assert remaining_session is None

        # An unknown token must also be rejected.
        invalid_result = get_session_user(
            db,
            "this-is-not-a-valid-session",
        )

        assert invalid_result is None

    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()

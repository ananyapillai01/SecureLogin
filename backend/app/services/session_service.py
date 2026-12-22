
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.user import User
from app.models.user_session import UserSession


SESSION_DURATION_HOURS = 24


def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session(db: Session, user: User) -> tuple[str, UserSession]:
    token = secrets.token_urlsafe(32)
    token_hash = hash_session_token(token)

    session = UserSession(
        token_hash=token_hash,
        user_id=user.id,
        expires_at=datetime.now(timezone.utc)
        + timedelta(hours=SESSION_DURATION_HOURS),
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return token, session


def get_active_session(db: Session, token: str) -> UserSession | None:
    token_hash = hash_session_token(token)

    session = (
        db.query(UserSession)
        .filter(UserSession.token_hash == token_hash)
        .first()
    )

    if session is None:
        return None

    now = datetime.now(timezone.utc)

    expires_at = session.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= now:
        db.delete(session)
        db.commit()
        return None

    return session


def get_session_user(db: Session, token: str) -> User | None:
    session = get_active_session(db, token)

    if session is None:
        return None

    user = db.query(User).filter(User.id == session.user_id).first()

    if user is None or not user.is_active:
        db.delete(session)
        db.commit()
        return None

    return user


def delete_session(db: Session, token: str) -> bool:
    token_hash = hash_session_token(token)

    session = (
        db.query(UserSession)
        .filter(UserSession.token_hash == token_hash)
        .first()
    )

    if session is None:
        return False

    db.delete(session)
    db.commit()

    return True

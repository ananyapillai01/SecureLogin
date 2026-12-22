from app.db.session import Base, engine
from app.models.user import User
from app.models.user_session import UserSession


def init_db():
    Base.metadata.create_all(bind=engine)
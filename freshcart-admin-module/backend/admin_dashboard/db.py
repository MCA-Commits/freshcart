"""Database connection. At integration, replace get_db with the team's shared dependency."""
from sqlalchemy import create_engine

from .config import DATABASE_URL

engine = create_engine(DATABASE_URL)


def get_db():
    with engine.connect() as conn:
        yield conn

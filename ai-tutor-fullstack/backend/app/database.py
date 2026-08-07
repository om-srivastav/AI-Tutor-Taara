"""
database.py
-----------
SQLAlchemy engine + session setup.
Works out of the box with SQLite and is drop-in compatible with PostgreSQL
by simply changing DATABASE_URL in the .env file.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

# SQLite needs this connect_arg when used with multiple threads (FastAPI's default).
# PostgreSQL / other DBs don't need it, so we only add it conditionally.
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a DB session and guarantees it is closed
    after the request finishes, even if an exception is raised.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

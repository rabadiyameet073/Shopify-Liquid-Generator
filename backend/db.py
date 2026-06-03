"""
Database setup — SQLAlchemy engine, session factory, and Base class.
Uses DATABASE_URL from config to connect to PostgreSQL.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from typing import Generator

from config import settings

# TODO: Create engine using settings.DATABASE_URL with pool_pre_ping=True
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# TODO: Create session factory bound to engine
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all SQLAlchemy models
Base = declarative_base()


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency — provides a database session per request, auto-closes."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

"""Database configuration and session management."""

import logging
import os
from contextlib import contextmanager
from typing import Generator, Optional

from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.pool import StaticPool

logger = logging.getLogger(__name__)

Base = declarative_base()

_engine = None
_SessionLocal = None


def init_db(database_url: str):
    """Initialize database engine and session factory."""
    global _engine, _SessionLocal

    _engine = create_engine(
        database_url,
        poolclass=StaticPool,
        connect_args={"check_same_thread": False} if "sqlite" in database_url else {},
    )
    _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)

    # Create tables
    Base.metadata.create_all(bind=_engine)
    logger.info(f"Database initialized: {database_url}")


def get_db() -> Generator[Session, None, None]:
    """Dependency for FastAPI routes."""
    db = _SessionLocal()
    try:
        yield db
    finally:
        db.close()


class DatabaseManager:
    def __init__(self, database_url: Optional[str] = None):
        self.database_url = database_url or os.getenv(
            "DATABASE_URL", "sqlite:///netsentinel.db"
        )
        init_db(self.database_url)

    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        session = _SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def health_check(self) -> dict:
        try:
            with self.get_session() as session:
                session.execute(text("SELECT 1"))
            return {"status": "healthy", "database": "connected"}
        except Exception as exc:
            logger.error(f"Database health check failed: {exc}")
            return {"status": "unhealthy", "error": str(exc)}

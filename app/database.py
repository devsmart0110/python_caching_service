"""Database configuration and session management."""
from sqlmodel import SQLModel, create_engine, Session
from typing import Generator

# SQLite database URL (can be changed to PostgreSQL)
DATABASE_URL = "sqlite:///./caching_service.db"

# Create engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def init_db() -> None:
    """Initialize database by creating all tables."""
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """Dependency for getting database session."""
    with Session(engine) as session:
        yield session


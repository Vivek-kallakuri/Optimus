"""
Database engine and session management.
Uses SQLModel for ORM with SQLite backend.
"""
from sqlmodel import create_engine, SQLModel, Session
from .config import settings
import logging

logger = logging.getLogger(__name__)

# Create engine with WAL mode for better concurrency
connect_args = {"check_same_thread": False}
if settings.database_url.startswith("sqlite"):
    # Enable Write-Ahead Logging for SQLite
    connect_args["timeout"] = 30

engine = create_engine(
    settings.database_url,
    echo=settings.debug,
    connect_args=connect_args
)


def create_db_and_tables():
    """Create all database tables."""
    SQLModel.metadata.create_all(engine)
    
    # Enable WAL mode for SQLite
    if settings.database_url.startswith("sqlite"):
        with engine.connect() as conn:
            conn.exec_driver_sql("PRAGMA journal_mode=WAL")
            conn.exec_driver_sql("PRAGMA synchronous=NORMAL")
    
    logger.info("Database tables created successfully")


def get_session():
    """Dependency for getting database sessions."""
    with Session(engine) as session:
        yield session


def init_default_user():
    """Initialize default user if not exists (single-user mode)."""
    from .models import User
    
    with Session(engine) as session:
        user = session.get(User, settings.default_user_id)
        if not user:
            user = User(id=settings.default_user_id, username="default")
            session.add(user)
            session.commit()
            logger.info(f"Created default user with ID {settings.default_user_id}")
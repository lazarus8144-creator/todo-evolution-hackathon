"""
SP-T007: Database connection management for Neon PostgreSQL

Provides SQLModel engine and session factory configured for serverless PostgreSQL.
Implements connection pooling optimized for Neon's serverless architecture.
"""

from sqlmodel import Session, create_engine
from src.config import settings

# SP-T007: SQLModel engine configuration for Neon Serverless PostgreSQL
# Connection pooling configured for serverless environment with appropriate limits
engine = create_engine(
    settings.database_url,
    echo=settings.environment == "development",  # Log SQL in development only
    pool_pre_ping=True,  # Verify connections before use
    pool_size=5,  # Base connection pool size
    max_overflow=10,  # Additional connections allowed
    pool_recycle=3600,  # Recycle connections after 1 hour (serverless optimization)
    connect_args={
        "sslmode": "require",  # Enforce SSL for Neon connections
        "connect_timeout": 10,  # Connection timeout in seconds
    },
)


def get_session() -> Session:
    """
    Create a new database session.

    This function is typically used as a FastAPI dependency via get_db().
    Sessions are automatically managed (created, committed, rolled back, closed)
    by the dependency injection system.

    Returns:
        Session: SQLModel session for database operations
    """
    return Session(engine)

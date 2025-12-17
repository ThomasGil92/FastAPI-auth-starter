"""Database configuration and session management.

This module sets up the async SQLAlchemy engine and provides
database session dependency for FastAPI endpoints.
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# SQLite database URL with async driver (aiosqlite)
DATABASE_URL = "sqlite+aiosqlite:///./database.db"

# Create async engine for database operations
# echo=True enables SQL query logging for debugging
engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    future=True,
)

# Session factory for creating database sessions
# expire_on_commit=False prevents objects from expiring after commit
AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db():
    """Dependency that provides a database session to FastAPI endpoints.
    
    Yields:
        AsyncSession: Database session that automatically closes after use
    """
    async with AsyncSessionLocal() as session:
        yield session

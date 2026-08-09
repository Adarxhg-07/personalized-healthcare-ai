"""Database session management and utilities."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.config import settings

# Create async engine
if settings.debug:
    # SQLite
    engine = create_async_engine(
        settings.database_url,
        echo=settings.debug,
    )
else:
    engine = create_async_engine(
        settings.database_url.replace("mysql+pymysql", "mysql+aiomysql"),
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        echo=settings.debug,
    )

# Create sync engine for setup scripts
from sqlalchemy import create_engine as create_sync_engine

if settings.debug:
    sync_engine = create_sync_engine(
        settings.database_url,
        echo=settings.debug,
    )
else:
    sync_engine = create_sync_engine(
        settings.database_url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        echo=settings.debug,
    )

# Create async session factory
async_session = async_sessionmaker(engine, expire_on_commit=False)


@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Get database session with automatic cleanup."""
    session = async_session()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for getting database session."""
    async with get_db_session() as session:
        yield session


async def create_tables():
    """Create all database tables."""
    from .db_models import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_tables():
    """Drop all database tables."""
    from .db_models import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

"""Database engines and sessions.

Two engines by design:
- async engine (asyncpg)  -> used by the FastAPI request path.
- sync engine  (psycopg)  -> used by the Celery worker (ingestion), where a
  synchronous SQLAlchemy session is simpler and safer inside a task.

Both point at the same local Postgres. `Base` is shared so models map to the
same tables regardless of which session opens them.
"""
from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings


class Base(DeclarativeBase):
    pass


# ── Async (API) ──────────────────────────────────────────────────────────
async_engine = create_async_engine(settings.database_url, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(
    async_engine, expire_on_commit=False, class_=AsyncSession
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency — yields an async session per request."""
    async with AsyncSessionLocal() as session:
        yield session


# ── Sync (Celery worker) ─────────────────────────────────────────────────
sync_engine = create_engine(settings.sync_database_url, pool_pre_ping=True)
SyncSessionLocal = sessionmaker(bind=sync_engine, expire_on_commit=False)


@contextmanager
def sync_session():
    """Context-managed sync session for the ingestion worker."""
    session = SyncSessionLocal()
    try:
        yield session
    finally:
        session.close()

"""Celery application. Redis is both broker and result backend.

The worker uses a SYNC SQLAlchemy session (app.database.sync_session) — see
tasks.py. Local embedding runs in-process here, which is why the worker holds
the model in memory.
"""
from __future__ import annotations

from celery import Celery

from app.config import settings

celery_app = Celery(
    "counselos",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_track_started=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    worker_prefetch_multiplier=1,
)

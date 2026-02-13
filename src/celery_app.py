"""Celery application for async notification processing."""
from celery import Celery

from src.config import get_settings

settings = get_settings()
# Standalone mode: run tasks synchronously, no Redis/worker needed
_eager = settings.task_always_eager or getattr(settings, "use_standalone", False)
_broker = "memory://" if _eager else settings.redis_url
# Eager mode: no result backend needed (tasks run synchronously)
_backend = None if _eager else settings.redis_url

celery_app = Celery(
    "notification_worker",
    broker=_broker,
    backend=_backend,
    include=["src.workers.tasks"],
)

celery_app.conf.update(
    task_always_eager=_eager,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,  # Ack after task completes (reliable delivery)
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,  # One task at a time per worker for reliability
    beat_schedule={
        "process-pending-notifications": {
            "task": "src.workers.tasks.process_pending_notifications",
            "schedule": 30.0,  # Every 30 seconds
        },
    },
)

# backend/workers/celery_app.py
from celery import Celery
from backend.config import get_settings

settings = get_settings()
celery_app = Celery(
    "gerador_videos",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["backend.workers.tasks"],
)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="America/Sao_Paulo",
    worker_concurrency=1,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

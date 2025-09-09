"""Celery application configuration"""
from celery import Celery
from app.core.config import settings

# Create Celery instance
celery_app = Celery(
    "soque",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.features.posts.tasks.publish_tasks",
    ]
)

# Celery configuration
celery_app.conf.update(
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes max
    task_soft_time_limit=25 * 60,  # 25 minutes soft limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    result_expires=3600,  # Results expire after 1 hour
)


"""
Celery configuration and app setup
"""
from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

celery_app = Celery(
    "contractcheck",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.tasks.contract_tasks"],
)

# Exponential backoff delays: 1s, 5s, 15s
RETRY_DELAYS = [1, 5, 15]

# Celery configuration
celery_app.conf.update(
    # Serialization
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    
    # Timezone
    timezone="Australia/Sydney",
    enable_utc=True,
    
    # Task tracking
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes max
    task_soft_time_limit=25 * 60,  # 25 minutes soft limit
    
    # Worker settings
    worker_prefetch_multiplier=1,  # One task at a time per worker
    worker_concurrency=4,
    
    # Result backend settings
    result_expires=3600,  # Results expire after 1 hour
    
    # Default retry policy for all tasks
    task_default_retry_delay=1,  # 1 second default
    task_max_retries=3,
    
    # Acknowledge tasks after they complete (not before)
    task_acks_late=True,
    
    # Reject tasks that can't be serialized
    task_reject_on_worker_lost=True,
)

# Task routing - send different task types to different queues
celery_app.conf.task_routes = {
    "app.tasks.contract_tasks.analyze_contract": {"queue": "analysis"},
    "app.tasks.contract_tasks.generate_report": {"queue": "reports"},
    "app.tasks.contract_tasks.send_notification_email": {"queue": "notifications"},
}

# Rate limits for tasks
celery_app.conf.task_annotations = {
    "app.tasks.contract_tasks.analyze_contract": {
        "rate_limit": "10/m",  # Max 10 analyses per minute
    },
    "app.tasks.contract_tasks.send_notification_email": {
        "rate_limit": "30/m",  # Max 30 emails per minute
    },
}

# Periodic tasks (if needed)
celery_app.conf.beat_schedule = {
    # Example: Clean up old tasks every hour
    # "cleanup-old-tasks": {
    #     "task": "app.tasks.maintenance.cleanup_old_tasks",
    #     "schedule": crontab(minute=0),  # Every hour
    # },
}


def get_retry_delay(retry_count: int) -> int:
    """
    Get the delay for a retry attempt using exponential backoff.
    
    Retry Policy:
    - Retry 1: 1 second
    - Retry 2: 5 seconds
    - Retry 3: 15 seconds
    
    Args:
        retry_count: Current retry attempt (0-indexed)
    
    Returns:
        Delay in seconds
    """
    if retry_count < len(RETRY_DELAYS):
        return RETRY_DELAYS[retry_count]
    return RETRY_DELAYS[-1]

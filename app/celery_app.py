from celery import Celery

from app.config import settings


celery_app = Celery(
    "news_parser",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks"]
)

celery_app.conf.update(
    task_track_started=True,
    task_routes={"app.tasks.publish_*": {"queue": "telegram"}},
    timezone="Europe/Kyiv",
    beat_schedule={
        "collect-news": {
            "task": "app.tasks.collect_all",
            "schedule": settings.collect_every_minutes * 60,
        },
        "publish-next": {
            "task": "app.tasks.publish_next",
            "schedule": settings.publish_every_minutes * 60,
        },
    }
)
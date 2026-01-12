import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("blitzninja")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "cleanup-stale-media-assets": {
        "task": "core.tasks.cleanup_stale_media_assets",
        "schedule": crontab(minute=0),  # Every hour
    },
}

from celery import Celery
from src.core.config import settings

# 创建Celery应用
celery_app = Celery(
    "ai_comic_platform",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["src.tasks.storyboard", "src.tasks.image_generation"]
)

# Celery配置
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30分钟
    task_soft_time_limit=25 * 60,  # 25分钟
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

if __name__ == "__main__":
    celery_app.start()

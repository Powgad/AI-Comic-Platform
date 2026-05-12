import logging
from celery import shared_task
from src.services.ai_service import AIService

logger = logging.getLogger(__name__)

@shared_task(name="tasks.generate_storyboard")
def generate_storyboard(task_id: int, project_id: int, novel_content: str):
    """
    异步生成分镜任务
    """
    try:
        logger.info(f"开始生成分镜，任务ID: {task_id}, 项目ID: {project_id}")

        ai_service = AIService()

        # 调用AI服务生成分镜
        storyboard_data = ai_service.generate_storyboard(novel_content)

        logger.info(f"分镜生成成功，任务ID: {task_id}")

        return {
            "task_id": task_id,
            "status": "completed",
            "result": storyboard_data
        }

    except Exception as e:
        logger.error(f"分镜生成失败，任务ID: {task_id}, 错误: {e}", exc_info=True)
        return {
            "task_id": task_id,
            "status": "failed",
            "error": str(e)
        }

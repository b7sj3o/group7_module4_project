from celery.result import AsyncResult
from fastapi import APIRouter

from app.api.schemas import TaskOut
from app.celery_app import celery_app

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: str):
    task = AsyncResult(task_id, app=celery_app)
    if isinstance(task.result, Exception):  # FAILURE або RETRY
        return TaskOut(task_id=task_id, status=task.status, error=repr(task.result))
    return TaskOut(task_id=task_id, status=task.status, result=task.result)
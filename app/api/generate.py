from fastapi import APIRouter, HTTPException

from app.ai.client import AIError, AIResult, AIUnavailable, ask_ai
from app.api.schemas import GenerateIn, TaskStarted
from app.db import SessionDep
from app.models import NewsItem
from app.tasks import generate_post

router = APIRouter(prefix="/api/generate", tags=["generate"])


@router.post("", response_model=AIResult)
async def generate_text(data: GenerateIn):
    try:
        return await ask_ai(data.text)
    except AIUnavailable as exc:
        raise HTTPException(503, str(exc))
    except AIError as exc:
        raise HTTPException(502, str(exc))
    
    

@router.post("/{news_id}", response_model=TaskStarted, status_code=202)
async def generate_for_news(news_id: int, session: SessionDep):
    if await session.get(NewsItem, news_id) is None:
        raise HTTPException(404, "Новину не знайдено")
    return TaskStarted(task_id=generate_post.delay(news_id).id)
        
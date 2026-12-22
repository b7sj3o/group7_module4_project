from fastapi import APIRouter, Query
from sqlalchemy import select

from app.api.schemas import NewsOut, TaskStarted
from app.db import SessionDep
from app.models import NewsItem
from app.tasks import collect_all

router = APIRouter(prefix="/api/news", tags=["news"])


@router.get("", response_model=list[NewsOut])
async def list_news(
    session: SessionDep,
    source_id: int | None = None,
    is_relevant: bool | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    query = (
        select(NewsItem)
        .order_by(NewsItem.published_at.desc())
        .limit(limit)
        .offset(offset)
    )
    if source_id is not None:
        query = query.where(NewsItem.source_id == source_id)
    if is_relevant is not None:
        query = query.where(NewsItem.is_relevant == is_relevant) 
    return await session.scalars(query)


@router.post("/collect", response_model=TaskStarted, status_code=202)
async def collect_news():
    return TaskStarted(task_id=collect_all.delay().id)
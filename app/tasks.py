import asyncio

from sqlalchemy import select

from app.celery_app import celery_app
from app.db import WorkerSession
from app.models import Source, SourceType
from app.news_parser import collector


async def _collect_source(source_id: int) -> dict | None:
    async with WorkerSession() as session:
        source = await session.get(Source, source_id)
        if source is None:  # видалили, поки задача чекала в черзі
            return None
        result = await collector.collect_source(session, source)
        return result.model_dump()


@celery_app.task
def collect_source(source_id: int) -> dict | None:
    return asyncio.run(_collect_source(source_id))


async def _enabled_sources() -> list[Source]:
    async with WorkerSession() as session:
        return (await session.scalars(select(Source).where(Source.enabled))).all()


@celery_app.task
def collect_all() -> dict[str, str]:
    task_ids = {}
    for source in asyncio.run(_enabled_sources()):
        queue = "telegram" if source.type == SourceType.tg else "celery"
        task = collect_source.apply_async(args=[source.id], queue=queue)
        task_ids[f"{source.id}. {source.name}"] = task.id
    return task_ids
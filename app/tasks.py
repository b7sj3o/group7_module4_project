import asyncio

from sqlalchemy import select

from app.ai.client import AIError, AIUnavailable
from app.ai.generator import generate_post as ai_generate_post, mark_failed
from app.celery_app import celery_app
from app.db import WorkerSession
from app.config import settings
from app.models import Source, SourceType
from app.news_parser import collector
from app.telegram import publisher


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
    # result = asyncio.run(_collect_source(source_id))
    # if result:
    #     for news_id in result["relevant_ids"]:
    #         generate_post.delay(news_id)
    # return result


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


async def _generate_post(news_id: int) -> dict:
    async with WorkerSession() as session:
        post = await ai_generate_post(session, news_id)
        return {"post_id": post.id if post else None}
    

async def _generation_failed(news_id: int, error: str) -> dict:
    async with WorkerSession() as session:
        await mark_failed(session, news_id, error)
        return {"error": error}
    
    
@celery_app.task(bind=True, max_retries=3, rate_limit=settings.ai_rate_limit)
def generate_post(self, news_id: int) -> dict:
    try:
        return asyncio.run(_generate_post(news_id))
    except AIError as exc:
        retries = self.request.retries
        if isinstance(exc, AIUnavailable) and retries < self.max_retries:
            raise self.retry(exc=exc, countdown=settings.ai_retry_delay * 2**retries)
        return asyncio.run(_generation_failed(news_id, str(exc)))
    
    
async def _publish_next() -> dict:
    async with WorkerSession() as session:
        for _ in range(3):
            news_id = await publisher.next_news_id(session)
            
            if news_id is None:
                return {"result": "no fresh news"}
            
            try:
                post = await ai_generate_post(session, news_id)
            except AIUnavailable as exc:  # спробуємо на наступному запуску Beat
                return {"news_id": news_id, "result": f"ai unavailable: {exc}"}
            except AIError as exc:
                await mark_failed(session, news_id, str(exc))
                continue
            
            if post is None:
                continue
            
            return {"post_id": post.id, "result": await publisher.publish_post(session, post.id)}
        return {"result": "no relevant news after 3 tries"}
    
    
@celery_app.task
def publish_next() -> dict:
    return asyncio.run(_publish_next())


async def _publish_post(post_id: int) -> dict:
    async with WorkerSession() as session:
        return {"post_id": post_id, "result": await publisher.publish_post(session, post_id)}


@celery_app.task
def publish_post(post_id: int) -> dict:
    return asyncio.run(_publish_post(post_id))
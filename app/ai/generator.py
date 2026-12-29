import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.client import ask_ai
from app.config import settings
from app.models import NewsItem, Post, PostStatus
from app.error_log import log_error

logger = logging.getLogger(__name__)


async def _get_post(session: AsyncSession, news_id: int) -> Post | None:
    return await session.scalar(select(Post).where(Post.news_id == news_id))


async def generate_post(session: AsyncSession, news_id: int) -> Post | None:
    news = await session.get(NewsItem, news_id)
    if news is None:
        return None
    post = await _get_post(session, news_id)
    if post and post.status == PostStatus.published:
        return post
    
    result = await ask_ai(f"{news.title}\n\n{news.summary}")
    news.language = result.language[:20]
    news.is_relevant = result.relevant and result.language in settings.ai_languages
    
    if not news.is_relevant:
        if post:
            await session.delete(post)
        await session.commit()
        return None
    
    if post is None:
        post = Post(news_id=news_id)
        session.add(post)
    post.generated_text = result.text
    post.status = PostStatus.new
    await session.commit()
    return post


async def mark_failed(session: AsyncSession, news_id: int, error: str) -> None:
    logger.warning("Новина %s: %s", news_id, error)
    await log_error(session, "generate", f"Новина {news_id}: {error}")
    post = await _get_post(session, news_id)
    if post is None:
        post = Post(news_id=news_id)
        session.add(post)
    if not post.generated_text:  # невдала перегенерація не псує готовий пост
        post.status = PostStatus.failed
    await session.commit()
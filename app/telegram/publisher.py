import logging
import re
from datetime import UTC, datetime, timedelta

from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from telethon import TelegramClient
from telethon.errors import RPCError

from app.config import settings
from app.models import NewsItem, Post, PostStatus
from app.telegram.client import telegram_client
from app.error_log import log_error


logger = logging.getLogger(__name__)

MESSAGE_LIMIT = 4096
FRESH_FOR = timedelta(days=1)


async def next_news_id(session: AsyncSession) -> int | None:
    """Найсвіжіша релевантна новина за добу, для якої ще немає поста."""
    return await session.scalar(
        select(NewsItem.id)
        .outerjoin(Post, Post.news_id == NewsItem.id)
        .where(
            NewsItem.is_relevant,
            NewsItem.published_at >= datetime.now(UTC) - FRESH_FOR,
            Post.id.is_(None),
        )
        .order_by(NewsItem.published_at.desc())
        .limit(1)
    )

async def send_to_channel(client: TelegramClient, text: str) -> int:
    channel = settings.tg_channel
    if re.fullmatch(r"-?\d+", channel):  # id приватного каналу має бути числом, а не рядком
        channel = int(channel)
    message = await client.send_message(channel, text)
    return message.id


def _message_text(post: Post) -> str:
    link = f"\n\n{post.news.url}" if post.news.url else ""
    return post.generated_text[: MESSAGE_LIMIT - len(link)] + link


async def publish_post(session: AsyncSession, post_id: int) -> str:
    async with Redis.from_url(settings.redis_url) as redis:
        if not await redis.set(f"publish:{post_id}", 1, nx=True, ex=120):
            return "locked"
        
        try:
            post = await session.get(Post, post_id, populate_existing=True)
            
            if post is None or not post.generated_text:
                return "nothing to publish"
            if post.status == PostStatus.published:
                return "already published"
            
            try:
                async with telegram_client() as client:
                    post.tg_message_id = await send_to_channel(client, _message_text(post))
            except (RPCError, OSError, ValueError) as exc:
                logger.warning("Пост %s: %r", post_id, exc)
                await log_error(session, "publish", f"Пост {post_id}: {exc!r}")
                post.status = PostStatus.failed
                await session.commit()
                return "failed"
            
            post.status = PostStatus.published
            post.published_at = datetime.now(tz=UTC)
            await session.commit()
            logger.info("Пост %s опубліковано", post_id)
            return "published"
            
        finally:
            await redis.delete(f"publish:{post_id}")
import logging

import httpx
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from telethon.errors import RPCError

from app.api.schemas import CollectResult
from app.models import Keyword, NewsItem, Source, SourceType
from app.news_parser.filters import matches_keywords
from app.news_parser.sites import ParsedNews, parse_rss
from app.news_parser.telegram import parse_channel
from app.utils import content_hash
from app.error_log import log_error

logger = logging.getLogger(__name__)

PARSERS = {
    SourceType.rss: parse_rss,
    SourceType.tg: parse_channel
}


async def save_news(
    session: AsyncSession, source: Source, items: list[ParsedNews]
) -> list[NewsItem]:
    if not items:
        return []
    words = (await session.scalars(select(Keyword.word))).all()
    rows = [
        {
            "source_id": source.id,
            "title": item.title,
            "url": item.url,
            "summary": item.summary,
            "raw_text": item.raw_text,
            "published_at": item.published_at,
            "content_hash": content_hash(item.title),
            "is_relevant": matches_keywords(f"{item.title} {item.summary}", words)
        }
        for item in items
    ]
    query = (
        insert(NewsItem).values(rows).on_conflict_do_nothing().returning(NewsItem)
    )
    news = (await session.scalars(query)).all()
    await session.commit()
    return news



async def collect_source(session: AsyncSession, source: Source) -> CollectResult:
    try:
        items = await PARSERS[source.type](source.url)
    except (httpx.HTTPError, ValueError, RPCError, OSError) as exc:
        logger.warning("%s: %r", source.name, exc)
        await log_error(session, "collect", f"{source.name}, {exc!r}")
        return CollectResult(source=source.name, found=0, new=0, error=repr(exc))
    news = await save_news(session, source, items)
    logger.info("%s: знайдено %s, нових %s", source.name, len(items), len(news))
    return CollectResult(
        source=source.name,
        found=len(items),
        new=len(news),
        relevant_ids=[item.id for item in news if item.is_relevant]
    )

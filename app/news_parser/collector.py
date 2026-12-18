import logging

import httpx
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from telethon.errors import RPCError

from app.api.schemas import CollectResult
from app.models import NewsItem, Source, SourceType
from app.news_parser.sites import ParsedNews, parse_rss
from app.news_parser.telegram import parse_channel
from app.utils import content_hash

logger = logging.getLogger(__name__)

PARSERS = {
    SourceType.rss: parse_rss,
    SourceType.tg: parse_channel
}


async def save_news(
    session: AsyncSession, source: Source, items: list[ParsedNews]
) -> int:
    if not items:
        return 0
    rows = [
        {
            "source_id": source.id,
            "title": item.title,
            "url": item.url,
            "summary": item.summary,
            "raw_text": item.raw_text,
            "published_at": item.published_at,
            "content_hash": content_hash(item.title),
        }
        for item in items
    ]
    query = (
        insert(NewsItem).values(rows).on_conflict_do_nothing().returning(NewsItem.id)
    )
    new_ids = (await session.scalars(query)).all()
    await session.commit()
    return len(new_ids)



async def collect_source(session: AsyncSession, source: Source) -> CollectResult:
    try:
        items = await PARSERS[source.type](source.url)
    except (httpx.HTTPError, ValueError, RPCError, OSError) as exc:
        logger.warning("%s: %r", source.name, exc)
        return CollectResult(source=source.name, found=0, new=0, error=repr(exc))
    new = await save_news(session, source, items)
    logger.info("%s: знайдено %s, нових %s", source.name, len(items), new)
    return CollectResult(source=source.name, found=len(items), new=new)

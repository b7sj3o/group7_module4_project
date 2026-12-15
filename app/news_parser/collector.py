from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import CollectResult
from app.models import NewsItem, Source, SourceType
from app.news_parser.sites import parse_rss
from app.utils import content_hash


PARSERS = {
    SourceType.rss: parse_rss,
    # SourceType.tg: parse_tg
}


async def collect_source(session: AsyncSession, source: Source) -> CollectResult:
    content_hashes = (await session.scalars(select(NewsItem.content_hash))).all()
    
    items = await PARSERS[source.type](source.url)
    items = [item for item in items if item not in content_hashes]
    session.add_all(
        NewsItem(
            source_id=source.id,
            title=item.title,
            url=item.url,
            summary=item.summary,
            raw_text=item.raw_text,
            published_at=item.published_at,
            content_hash=content_hash(item.title),
        )
        for item in items
    )
    await session.commit()
    return CollectResult(source=source.name, found=len(items), new=len(items))


async def collect_all(session: AsyncSession) -> list[CollectResult]:
    sources = await session.scalars(
        select(Source).where(Source.enabled).order_by(Source.id)
    )
    return [await collect_source(session, source) for source in sources.all()]
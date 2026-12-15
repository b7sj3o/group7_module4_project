from dataclasses import dataclass
from datetime import UTC, datetime

import feedparser
import httpx

from app.config import settings
from app.utils import clean_html


@dataclass
class ParsedNews:
    title: str
    url: str | None
    summary: str
    published_at: datetime
    raw_text: str | None = None
    

def _published(entry) -> datetime:
    # time.struct_time в UTC, а не datetime; буває відсутній
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if parsed is None:
        return datetime.now(UTC)
    return datetime(*parsed[:6], tzinfo=UTC)
    
    
async def parse_rss(url: str, limit: int = 20) -> list[ParsedNews]:
    async with httpx.AsyncClient(
        timeout=settings.http_timeout,
        follow_redirects=True,
        headers={"User-Agent": settings.user_agent},
    ) as client:
        response = await client.get(url)
        response.raise_for_status()
        
    feed = feedparser.parse(response.content)
    if feed.bozo and not feed.entries:
        raise ValueError(f"Це не RSS: {feed.bozo_exception}")
    
    return [
        ParsedNews(
        title=clean_html(entry.get("title"))[:100],
        url=entry.get("link"),
        summary=clean_html(entry.get("summary", ""))[:2000],
        raw_text=entry.get("title"),
        published_at=_published(entry)
    ) for entry in feed.entries[:limit] if entry.get("title") ]
    

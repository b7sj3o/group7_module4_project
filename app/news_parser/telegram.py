import logging
import re

from telethon.tl.types import Channel

from app.news_parser.sites import ParsedNews
from app.telegram.client import telegram_client


async def parse_channel(username: str, limit: int = 20) -> list[ParsedNews]:
    news = []
    async with telegram_client() as client:
        channel = await client.get_entity(username)
        if not isinstance(channel, Channel):
            raise ValueError(f"{username} - це не канал")

        async for message in client.iter_messages(channel, limit=limit):
            text = message.raw_text or ""
            # перший рядок, у якому є хоч одна літера; фото без підпису пропускаємо
            title = next(
                (line for line in text.splitlines() if re.search(r"\w", line)), None
            )
            if title is None:
                continue
            username = channel.usernames[0].username if channel.usernames else channel.username
            news.append(
                ParsedNews(
                    title=title.strip()[:300],
                    url=f"https://t.me/{username}/{message.id}",
                    summary=text[:2000],
                    raw_text=text,
                    published_at=message.date,
                )
            )
    return news

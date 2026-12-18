from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from telethon import TelegramClient
from telethon.sessions import StringSession

from app.config import settings


@asynccontextmanager
async def telegram_client() -> AsyncIterator[TelegramClient]:
    client = TelegramClient(
        StringSession(settings.tg_session), settings.tg_api_id, settings.tg_api_hash
    )
    await client.connect()
    try:
        if not await client.is_user_authorized():
            raise ValueError("TG_SESSION порожня або недійсна, запусти python login.py")
        yield client
    finally:
        await client.disconnect()
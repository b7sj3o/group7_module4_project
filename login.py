import asyncio

from telethon import TelegramClient
from telethon.sessions import StringSession

from app.config import settings


async def main():
    client = TelegramClient(StringSession(), settings.tg_api_id, settings.tg_api_hash)
    await client.start()  # телефон -> код з Telegram -> пароль 2FA, якщо є
    print("Встав цей рядок у .env:")
    print(f"TG_SESSION={client.session.save()}")
    await client.disconnect()


asyncio.run(main())

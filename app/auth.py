import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from pwdlib import PasswordHash
from redis.asyncio import Redis

from app.config import settings

COOKIE_NAME = "session"
password_hash = PasswordHash.recommended()
redis = Redis.from_url(settings.redis_url, decode_responses=True)


def check_credentials(username: str, password: str) -> bool:
    same_user = secrets.compare_digest(username.encode(), settings.admin_username.encode())
    same_password = password_hash.verify(password, settings.admin_password_hash)
    
    return same_user and same_password


async def create_session(username: str) -> str:
    token = secrets.token_urlsafe(32)
    await redis.set(f"session:{token}", username, ex=settings.session_ttl_seconds)
    return token


async def delete_session(token: str) -> None:
    await redis.delete(f"session:{token}")
    
    
async def too_many_attempts(ip: str) -> bool:
    key = f"login-fails:{ip}"
    fails = await redis.incr(key)
    if fails == 1:
        await redis.expire(key, 15 * 60)
    return fails > 5


async def get_current_admin(request: Request) -> str:
    token = request.cookies.get(COOKIE_NAME)
    username = await redis.get(f"session:{token}") if token else None
    if username is None:
        raise HTTPException(401, "Потрібно увійти")
    # поки адмін активний, сесія продовжується
    await redis.expire(f"session:{token}", settings.session_ttl_seconds)
    return username


AdminDep = Annotated[str, Depends(get_current_admin)]
from fastapi import APIRouter, HTTPException, Request, Response

from app.api.schemas import LoginIn
from app.auth import (
    COOKIE_NAME,
    AdminDep,
    check_credentials,
    create_session,
    delete_session,
    too_many_attempts,
)
from app.config import settings

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
async def login(data: LoginIn, request: Request, response: Response):
    if await too_many_attempts(request.client.host):
        raise HTTPException(429, "Забагато спроб, спробуй за 15 хвилин")
    if not check_credentials(data.username, data.password):
        raise HTTPException(401, "Невірний логін або пароль")
    token = await create_session(data.username)
    response.set_cookie(
        COOKIE_NAME,
        token,
        max_age=settings.session_ttl_seconds,
        httponly=True,  # JS сторінки куку не бачить: XSS її не вкраде
        samesite="strict",  # чужий сайт не надішле запит з нашою кукою
        secure=settings.cookie_secure,  # на проді з HTTPS - true
        path="/api",
    )
    return {"username": data.username}


@router.get("/me")
async def me(admin: AdminDep):
    return {"username": admin}


@router.post("/logout", status_code=204)
async def logout(request: Request, response: Response):
    if token := request.cookies.get(COOKIE_NAME):
        await delete_session(token)
    response.delete_cookie(COOKIE_NAME, path="/api")
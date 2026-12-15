from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.schemas import KeywordIn, KeywordOut
from app.db import SessionDep
from app.models import Keyword

router = APIRouter(prefix="/api/keywords", tags=["keywords"])


@router.get("", response_model=list[KeywordOut])
async def list_keywords(session: SessionDep):
    return await session.scalars(select(Keyword).order_by(Keyword.word))


@router.post("", response_model=KeywordOut, status_code=status.HTTP_201_CREATED)
async def create_keyword(data: KeywordIn, session: SessionDep):
    keyword = Keyword(word=data.word)
    session.add(keyword)
    try:
        await session.commit()
    except IntegrityError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Таке слово вже є")
    return keyword


@router.patch("/{keyword_id}", response_model=KeywordOut)
async def update_keyword(keyword_id: int, data: KeywordIn, session: SessionDep):
    keyword = await session.get(Keyword, keyword_id)
    if keyword is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Слово не знайдено")
    keyword.word = data.word
    try:
        await session.commit()
    except IntegrityError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Таке слово вже є")
    return keyword


@router.delete("/{keyword_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_keyword(keyword_id: int, session: SessionDep):
    keyword = await session.get(Keyword, keyword_id)
    if keyword is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Слово не знайдено")
    await session.delete(keyword)
    await session.commit()
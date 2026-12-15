from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.schemas import SourceCreate, SourceOut, SourceUpdate
from app.db import SessionDep
from app.models import Source, SourceType


router = APIRouter(prefix="/api/sources", tags=["sources"])


async def get_source_or_404(session: SessionDep, source_id: int) -> Source:
    source = await session.get(Source, source_id)
    if source is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Джерело не знайдено")
    return source


@router.get("", response_model=list[SourceOut])
async def list_sources(
    session: SessionDep, type: SourceType | None = None, enabled: bool | None = None
):
    query = select(Source).order_by(Source.id)
    if type is not None:
        query = query.where(Source.type == type)
    if enabled is not None:
        query = query.where(Source.enabled == enabled)
    return await session.scalars(query)


@router.post("", response_model=SourceOut, status_code=status.HTTP_201_CREATED)
async def create_source(data: SourceCreate, session: SessionDep):
    source = Source(**data.model_dump())
    session.add(source)
    try:
        await session.commit()
    except IntegrityError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Таке джерело вже є")
    return source



@router.get("/{source_id}", response_model=SourceOut)
async def get_source(source_id: int, session: SessionDep):
    return await get_source_or_404(session, source_id)


@router.patch("/{source_id}", response_model=SourceOut)
async def update_source(source_id: int, data: SourceUpdate, session: SessionDep):
    source = await get_source_or_404(session, source_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(source, field, value)
    try:
        await session.commit()
    except IntegrityError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Таке джерело вже є")
    return source


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(source_id: int, session: SessionDep):
    source = await get_source_or_404(session, source_id)
    await session.delete(source)
    await session.commit()
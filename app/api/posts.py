from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from app.api.schemas import PostOut
from app.db import SessionDep
from app.models import Post, PostStatus

router = APIRouter(prefix="/api/posts", tags=["posts"])


@router.get("", response_model=list[PostOut])
async def list_posts(
    session: SessionDep,
    status: PostStatus | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    query = select(Post).order_by(Post.id.desc()).limit(limit).offset(offset)
    if status is not None:
        query = query.where(Post.status == status)
    return await session.scalars(query)
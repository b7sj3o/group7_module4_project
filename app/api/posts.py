from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from app.api.schemas import PostOut, PostUpdate, TaskStarted
from app.db import SessionDep
from app.models import Post, PostStatus
from app.tasks import publish_post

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


@router.post("/{post_id}/publish", response_model=TaskStarted, status_code=202)
async def publish(post_id: int, session: SessionDep):
    post = await session.get(Post, post_id)
    if post is None:
        raise HTTPException(404, "Пост не знайдено")
    if post.status == PostStatus.published:
        raise HTTPException(409, "Пост уже опубліковано")
    if not post.generated_text:
        raise HTTPException(409, "У поста ще немає тексту")
    return TaskStarted(task_id=publish_post.delay(post_id).id)


@router.patch("/{post_id}", response_model=PostOut)
async def update_post(post_id: int, data: PostUpdate, session: SessionDep):
    post = await session.get(Post, post_id)
    if post is None:
        raise HTTPException(404, "Пост не знайдено")
    if post.status == PostStatus.published:
        raise HTTPException(409, "Пост уже опубліковано")
    post.generated_text = data.generated_text
    post.status = PostStatus.new  # виправлений вручну failed знову можна публікувати
    await session.commit()
    return post
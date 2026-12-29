from fastapi import APIRouter, Query
from sqlalchemy import select

from app.api.schemas import ErrorLogOut
from app.db import SessionDep
from app.models import ErrorLog

router = APIRouter(prefix="/api/logs", tags=["logs"])


@router.get("", response_model=list[ErrorLogOut])
async def list_logs(
    session: SessionDep,
    stage: str | None = None,
    limit: int = Query(50, ge=1, le=200),
):
    query = select(ErrorLog).order_by(ErrorLog.id.desc()).limit(limit)
    if stage is not None:
        query = query.where(ErrorLog.stage == stage)
    return await session.scalars(query)
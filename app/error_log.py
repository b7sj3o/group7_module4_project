from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ErrorLog


async def log_error(session: AsyncSession, stage: str, message: str) -> None:
    session.add(ErrorLog(stage=stage, message=message))
    await session.commit()
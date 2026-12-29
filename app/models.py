from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class SourceType(StrEnum):
    rss = "rss"
    tg = "tg"
    
    
class Source(Base):
    __tablename__ = "sources"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[SourceType] = mapped_column(Enum(SourceType, native_enum=False))
    name: Mapped[str]= mapped_column(String(100))
    url: Mapped[str] = mapped_column(String(500), unique=True) # @tg_username | RSS url
    enabled: Mapped[bool] = mapped_column(default=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    
    news: Mapped[list["NewsItem"]] = relationship(
        back_populates="source", passive_deletes=True
    )
    
    
class Keyword(Base):
    __tablename__ = "keywords"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    word: Mapped[str] = mapped_column(String(100), unique=True)
    
    

class NewsItem(Base):
    __tablename__ = "news_items"
        
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(300))
    language: Mapped[str|None] = mapped_column(String(20))
    url: Mapped[str | None] = mapped_column(String(1000), unique=True)
    summary: Mapped[str] = mapped_column(Text, default="")
    raw_text: Mapped[str] = mapped_column(Text)
    
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    content_hash: Mapped[str] = mapped_column(
        String(64), unique=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    
    is_relevant: Mapped[bool] = mapped_column(default=True, server_default="true")
    
    source_id: Mapped[int|None] = mapped_column(ForeignKey("sources.id", ondelete="SET NULL"), index=True)
    source: Mapped[Source|None] = relationship(back_populates="news")
    
    
class PostStatus(StrEnum):
    new = "new"
    published = "published"
    failed = "failed"

    
class Post(Base):
    __tablename__ = "posts"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    news_id: Mapped[int] = mapped_column(ForeignKey("news_items.id", ondelete="CASCADE"), unique=True)
    generated_text: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[PostStatus] = mapped_column(
        Enum(PostStatus, native_enum=False), default=PostStatus.new, index=True
    )
    tg_message_id: Mapped[int | None]
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    news: Mapped[NewsItem] = relationship(lazy="joined")
    
    
class ErrorLog(Base):
    __tablename__ = "error_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    stage: Mapped[str] = mapped_column(String(20))  # collect | generate | publish
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import PostStatus, SourceType


class SourceCreate(BaseModel):
    type: SourceType
    name: str = Field(min_length=1, max_length=100)
    url: str = Field(
        min_length=1, max_length=500, examples=["https://ain.ua/feed/", "@durov"]
    )
    enabled: bool = True


class SourceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    url: str | None = Field(default=None, min_length=1, max_length=500)
    enabled: bool | None = None


class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: SourceType
    name: str
    url: str
    enabled: bool
    created_at: datetime
    
    
class KeywordIn(BaseModel):
    word: str = Field(min_length=2, max_length=100)

    @field_validator("word")
    @classmethod
    def normalize(cls, value: str) -> str:
        return value.strip().lower()


class KeywordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    word: str
    

class NewsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_id: int|None
    title: str
    url: str | None
    summary: str
    is_relevant: bool
    language: str|None = None
    published_at: datetime


class CollectResult(BaseModel):
    source: str
    found: int
    new: int
    error: str | None = None
    relevant_ids: list[int] = []
    
    
class TaskStarted(BaseModel):
    task_id: str


class TaskOut(BaseModel):
    task_id: str
    status: str
    result: dict | None = None
    error: str | None = None
    

class GenerateIn(BaseModel):
    text: str = Field(min_length=10, max_length=10_000)
    
    
class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    news_id: int
    generated_text: str
    status: PostStatus
    tg_message_id: int | None
    published_at: datetime | None
    created_at: datetime
    news: NewsOut
    
    
class PostUpdate(BaseModel):
    generated_text: str = Field(min_length=1, max_length=4000)
    
    
class ErrorLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    stage: str
    message: str
    created_at: datetime
    
    
class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=200)
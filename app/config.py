from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    
    database_url: str
    # openai_key: str
    http_timeout: float = 10.0
    user_agent: str = "Mozilla/5.0 (compatible; aibot/0.1)"
    
    redis_url: str = "redis://127.0.0.1:6379/0"
    
    collect_every_minutes: int = 30
    
    tg_api_id: int
    tg_api_hash: str
    tg_session: str
    
    
settings = Settings()
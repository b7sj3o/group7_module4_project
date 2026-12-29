from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    
    database_url: str
    # openai_key: str
    http_timeout: float = 10.0
    user_agent: str = "Mozilla/5.0 (compatible; aibot/0.1)"
    
    redis_url: str = "redis://127.0.0.1:6379/0"
    
    
    tg_api_id: int
    tg_api_hash: str
    tg_session: str
    
    tg_channel: str = "me"  # @username або числовий id каналу; me = Збережені

    collect_every_minutes: int = 30
    publish_every_minutes: int = 60

    ai_provider: Literal["fake", "openai"] = "fake"
    ai_base_url: str = "https://api.openai.com/v1"
    ai_api_key: str = ""
    ai_model: str = "gpt-5.6-luna"
    ai_timeout: float = 60.0
    ai_rate_limit: str = "10/m"
    ai_retry_delay: int = 30
    ai_languages: list[str] = ["uk"]
    
    admin_username: str = "admin"
    admin_password_hash: str
    session_ttl_seconds: int = 7 * 24 * 3600 # 7 днів
    cookie_secure: bool = False # на проді з HTTPS - true
    
    
settings = Settings()
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    
    database_url: str
    # openai_key: str
    http_timeout: float = 10.0
    user_agent: str = "Mozilla/5.0 (compatible; aibot/0.1)"
    
    
settings = Settings()
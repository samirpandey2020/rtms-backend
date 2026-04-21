from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    PROJECT_NAME: str = "Real-Time Notification Service"
    DATABASE_URL: str = "sqlite+aiosqlite:///./notifications.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    USE_REDIS: bool = True
    
    WS_API_PREFIX: str = "/ws"
    
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()

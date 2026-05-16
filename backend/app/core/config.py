from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    PROJECT_NAME: str = "WordMemory API"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api"

    # Database
    DATABASE_URL: str = "sqlite:///./wordmemory.db"

    # JWT
    SECRET_KEY: str = "super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # WeChat Mini Program
    WX_APPID: Optional[str] = None
    WX_SECRET: Optional[str] = None
    WX_MOCK_MODE: bool = True  # Enable mock mode for development

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

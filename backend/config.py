import logging
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

logger = logging.getLogger(__name__)

DEFAULT_SECRET = "dev-secret-key-32-chars-xxxxxxxxx"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = ""
    gemini_api_key: str = ""
    elevenlabs_api_key: str = ""
    kling_api_key: str = ""
    kling_access_key: str = ""
    kling_secret_key: str = ""
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/oauth/google/callback"
    youtube_channel_id: str = ""
    app_secret_key: str = DEFAULT_SECRET
    app_username: str = "admin"
    app_password: str = "admin"
    data_dir: str = "/data"
    redis_url: str = "redis://localhost:6379/0"

@lru_cache()
def get_settings() -> Settings:
    s = Settings()
    if s.app_secret_key == DEFAULT_SECRET:
        logger.warning(
            "APP_SECRET_KEY está usando o valor padrão inseguro. "
            "Defina APP_SECRET_KEY no .env antes de usar em produção."
        )
    return s

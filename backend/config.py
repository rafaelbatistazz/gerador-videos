from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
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
    app_secret_key: str = "dev-secret-key-32-chars-xxxxxxxxx"
    app_username: str = "admin"
    app_password: str = "admin"
    data_dir: str = "/data"
    redis_url: str = "redis://localhost:6379/0"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

@lru_cache()
def get_settings() -> Settings:
    return Settings()

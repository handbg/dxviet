from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    secret_key: str = "change-me"

    basic_auth_username: str = "admin"
    basic_auth_password: str = "admin"

    database_url: str = "postgresql+psycopg2://ytb:ytb@postgres:5432/ytb_worker"

    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/1"

    storage_dir: str = "/app/storage"
    background_music_path: str = "/app/storage/assets/default_bgm.mp3"

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_image_model: str = "gpt-image-1"

    elevenlabs_api_key: str = ""
    elevenlabs_voice_id: str = "21m00Tcm4TlvDq8ikWAM"

    youtube_client_id: str = ""
    youtube_client_secret: str = ""
    youtube_refresh_token: str = ""
    youtube_channel_id: str = ""
    youtube_default_privacy: str = "private"
    youtube_daily_quota: int = 10000

    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    videos_per_week: int = 3
    planning_weeks: int = 2
    min_topic_cooldown_days: int = 30
    target_region: str = "US"

    model_config = SettingsConfigDict(env_file="../.env.example", env_file_encoding="utf-8", extra="ignore")


settings = Settings()

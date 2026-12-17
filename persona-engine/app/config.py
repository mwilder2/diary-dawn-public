# app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    TESTING: bool = True
    SQLALCHEMY_DATABASE_URI: str
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    LOG_DIR: str = "/codebase"
    LOG_FILE: str = "fastapi_app.log"
    MODEL_BASE_DIR: str = "/codebase/app/ml/classifiers"

    model_config = SettingsConfigDict(
        env_file=".env", case_sensitive=False, extra="ignore"
    )


settings = Settings()

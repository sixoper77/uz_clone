from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

ENV_PATH = Path(__file__).resolve().parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH) if ENV_PATH.exists() else ".env", extra="ignore"
    )
    secret_key: str
    postgres_password: str
    postgres_user: str
    postgres_db: str
    postgres_host: str = "localhost"
    postgres_port: int = 5433

    @property
    def db_url(self) -> URL:
        return URL.create(
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
            drivername="postgresql+asyncpg",
        )


settings = Settings()

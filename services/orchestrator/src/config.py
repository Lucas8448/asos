from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    redpanda_brokers: str = "localhost:19092"
    database_url: str = "sqlite+aiosqlite:///data/asos.db"

    model_config = {"env_file": ".env"}


settings = Settings()

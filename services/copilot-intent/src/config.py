from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    redpanda_brokers: str = "localhost:9092"
    database_url: str = "sqlite+aiosqlite:///./copilot_intent.db"
    use_copilot_sdk: bool = False

    model_config = {"env_prefix": "COPILOT_INTENT_", "extra": "ignore"}


settings = Settings()

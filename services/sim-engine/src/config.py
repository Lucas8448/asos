from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    redpanda_brokers: str = "localhost:19092"
    database_url: str = "sqlite+aiosqlite:///data/asos.db"
    duckdb_path: str = "/data/asos.duckdb"
    sim_seed: int = 42
    sim_tick_hz: int = 1

    model_config = {"env_file": ".env"}


settings = Settings()

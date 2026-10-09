from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / ".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AeroMorphNet API"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = True

    # Local development defaults to SQLite; Docker Compose overrides with PostgreSQL.
    database_url: str = "sqlite:///./aeromorphnet.db"
    redis_url: str = "redis://localhost:6379/0"

    schemas_dir: Path = PROJECT_ROOT / "schemas"
    exchange_dir: Path = PROJECT_ROOT / "exchange"
    data_dir: Path = PROJECT_ROOT / "data"
    artifacts_dir: Path = PROJECT_ROOT / "artifacts"

    # Integration availability is detected, never assumed.
    ansys_bridge_enabled: bool = False
    pyansys_available: bool = False
    xfoil_available: bool = False
    su2_available: bool = False

    use_celery: bool = False

    # Upload / request limits.
    max_upload_bytes: int = 8 * 1024 * 1024

    cors_origins: str = "http://localhost:4002,http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def exchange_incoming(self) -> Path:
        return self.exchange_dir / "incoming"

    @property
    def exchange_outgoing(self) -> Path:
        return self.exchange_dir / "outgoing"


@lru_cache
def get_settings() -> Settings:
    return Settings()

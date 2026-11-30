import os
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(os.environ.get("ETL_PROJECT_ROOT", Path(__file__).resolve().parents[1])).resolve()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / ".env", extra="ignore")

    source_database_url: str = "mysql+pymysql://etl_reader:reader_demo@127.0.0.1:3307/finance_source?charset=utf8mb4"
    target_database_url: str = "mysql+pymysql://etl_writer:writer_demo@127.0.0.1:3307/integration_target?charset=utf8mb4"
    storage_dir: Path = Path("storage")
    artifacts_dir: Path = Path("artifacts")
    max_upload_bytes: int = Field(default=2 * 1024 * 1024, ge=1, le=10 * 1024 * 1024)
    db_connect_timeout: int = Field(default=5, ge=1, le=30)
    log_level: str = "INFO"

    @field_validator("storage_dir", "artifacts_dir")
    @classmethod
    def absolute_path(cls, value: Path) -> Path:
        return (PROJECT_ROOT / value).resolve() if not value.is_absolute() else value.resolve()

    @field_validator("log_level")
    @classmethod
    def valid_log_level(cls, value: str) -> str:
        value = value.upper()
        if value not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError("LOG_LEVEL phải là DEBUG, INFO, WARNING, ERROR hoặc CRITICAL")
        return value

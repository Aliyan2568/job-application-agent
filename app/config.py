"""Application settings loaded from environment variables and .env."""

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """App settings. Relative paths are resolved from the project folder."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        validate_default=True,
    )

    resume_path: Path = Path("data/sample_resume.json")
    preferences_path: Path = Path("data/sample_preferences.json")
    database_path: Path = Path("data/scores.db")

    groq_api_key: SecretStr = SecretStr("")
    groq_model: str = "openai/gpt-oss-120b"  # scoring needs a model with strict mode

    @field_validator("resume_path", "preferences_path", "database_path")
    @classmethod
    def resolve_from_project_root(cls, path: Path) -> Path:
        """Make paths work no matter which folder the app is started from."""
        return PROJECT_ROOT / path


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (read the environment once)."""
    return Settings()

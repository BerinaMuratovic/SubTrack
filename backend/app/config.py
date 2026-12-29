"""Application settings, read from environment variables or the root .env file."""

from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/config.py -> backend/app -> backend -> repository root
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    """Each field is filled from the variable with the same name in capitals.

    Fields have no default values, so a missing variable stops the application.
    """

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        # Treat a variable without a value as missing.
        env_ignore_empty=True,
        # Allow variables in .env that the backend does not use.
        extra="ignore",
        # Keep values such as the password out of error messages.
        hide_input_in_errors=True,
    )

    postgres_user: str
    postgres_password: SecretStr
    postgres_db: str
    postgres_host: str
    postgres_port: int = Field(ge=1, le=65535)
    cors_origins: list[str]
    session_cookie_secure: bool

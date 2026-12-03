
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


# ============================================================
# Project Root Directory
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]


# ============================================================
# Application Settings
# ============================================================

class Settings(BaseSettings):
    """Central application configuration."""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --------------------------------------------------------
    # Application Configuration
    # --------------------------------------------------------

    app_name: str = "Telecom Multilingual AI Assistant"
    app_env: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # --------------------------------------------------------
    # Groq AI Configuration
    # --------------------------------------------------------

    groq_api_key: SecretStr
    groq_model: str = "openai/gpt-oss-20b"

    # --------------------------------------------------------
    # Database Configuration
    # --------------------------------------------------------

    database_url: str = (
        f"sqlite:///{(BASE_DIR / 'data' / 'telecom_ai.db').as_posix()}"
    )


# ============================================================
# Initialize Application Settings
# ============================================================

settings = Settings()

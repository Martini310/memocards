import json
import os
from pathlib import Path
from typing import List
from pydantic import ConfigDict, computed_field
from pydantic_settings import BaseSettings


def _parse_cors_origins(v: str) -> List[str]:
    """Parse CORS_ORIGINS from env: comma-separated string or JSON array."""
    if not v or not (s := v.strip()):
        return ["http://localhost:3000"]
    try:
        parsed = json.loads(s)
        if isinstance(parsed, list):
            return [str(x).strip() for x in parsed if str(x).strip()]
        if isinstance(parsed, str):
            s = parsed
    except (json.JSONDecodeError, TypeError):
        pass
    return [p.strip() for p in s.split(",") if p.strip()] or ["http://localhost:3000"]


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Project
    PROJECT_NAME: str = "Memocards API"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = os.environ.get(
        "DATABASE_URL",
        "postgresql+asyncpg://memocards:memocards@localhost:5432/memocards"
    )
    # JWT
    JWT_SECRET: str = os.environ.get("JWT_SECRET", "memocards-secret-key-change-in-production-2024")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24 * 7  # 7 days

    # TTS / LLM integration
    EMERGENT_LLM_KEY: str = os.environ.get("EMERGENT_LLM_KEY", "")
    OPENAI_API_KEY: str = os.environ.get("OPENAI_API_KEY", EMERGENT_LLM_KEY)
    TTS_CACHE_ENABLED: bool = True

    # File Storage
    ROOT_DIR: Path = Path(__file__).parent.parent.parent
    UPLOAD_DIR: Path = ROOT_DIR / "uploads"
    MAX_IMAGE_SIZE: int = 5 * 1024 * 1024  # 5MB
    MAX_AUDIO_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_IMAGE_TYPES: List[str] = [
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/gif",
    ]
    
    # CORS: stored as str so env is never JSON-parsed (avoids empty-string error in Docker)
    CORS_ORIGINS: str = "http://localhost:3000"

    @computed_field
    def CORS_ORIGINS_LIST(self) -> List[str]:
        return _parse_cors_origins(self.CORS_ORIGINS)
    
    # Refresh tokens
    REFRESH_TOKEN_DAYS: int = int(os.environ.get("REFRESH_TOKEN_DAYS", "30"))

    # Learning fallback configuration (used when no cards are due)
    LEARNING_FALLBACK_TARGET_REPETITION: int = int(
        os.environ.get("LEARNING_FALLBACK_TARGET_REPETITION", "3")
    )
    LEARNING_FALLBACK_TARGET_EASE_FACTOR: float = float(
        os.environ.get("LEARNING_FALLBACK_TARGET_EASE_FACTOR", "2.0")
    )
    LEARNING_FALLBACK_LIMIT: int = int(os.environ.get("LEARNING_FALLBACK_LIMIT", "50"))

    # Maximum interval (in days) SM-2 may schedule as next review when users
    # do immediate repeated reviews. This prevents runaway scheduling like 4+ months.
    LEARNING_MAX_INTERVAL_DAYS: int = int(os.environ.get("LEARNING_MAX_INTERVAL_DAYS", "30"))

    # Environment
    ENVIRONMENT: str = os.environ.get("ENVIRONMENT", "development")
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO")
    DEBUG: bool = os.environ.get("DEBUG", "false").lower() == "true"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create upload directories
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        (self.UPLOAD_DIR / "images").mkdir(exist_ok=True)
        (self.UPLOAD_DIR / "audio").mkdir(exist_ok=True)

        # Security check: require JWT_SECRET in non-development environments
        if self.ENVIRONMENT != "development" and not self.JWT_SECRET:
            raise ValueError("JWT_SECRET must be set when ENVIRONMENT != 'development'")

    # Pydantic v2 configuration
    model_config = ConfigDict(env_file='.env', case_sensitive=True)


settings = Settings()


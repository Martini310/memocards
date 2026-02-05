import os
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent

class Settings:
    # Project Info
    PROJECT_NAME: str = "Memocards"
    VERSION: str = "0.1.0"
    API_V1_PREFIX: str = "/api/v1"

    # Environment & Logging
    ENVIRONMENT: str = os.environ.get('ENVIRONMENT', 'development')  # development, production, test
    LOG_LEVEL: str = os.environ.get('LOG_LEVEL', 'INFO')

    # Database
    MONGO_URL: str = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    DB_NAME: str = os.environ.get('DB_NAME', 'memocards')
    
    # JWT
    JWT_SECRET: str = os.environ.get('JWT_SECRET', 'memocards-secret-key-change-in-production')
    JWT_ALGORITHM: str = 'HS256'
    JWT_EXPIRATION_HOURS: int = 24 * 7  # 7 days
    
    # TTS
    OPENAI_API_KEY: str = os.environ.get('EMERGENT_LLM_KEY', '')
    
    # File Storage
    UPLOAD_DIR: Path = ROOT_DIR / 'uploads'
    MAX_IMAGE_SIZE: int = 5 * 1024 * 1024  # 5MB
    MAX_AUDIO_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_IMAGE_TYPES: list = ['image/jpeg', 'image/png', 'image/webp', 'image/gif']
    
    # CORS
    CORS_ORIGINS: list = os.environ.get('CORS_ORIGINS', 'http://localhost:3000').split(',')
    
    def __init__(self):
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        (self.UPLOAD_DIR / 'images').mkdir(exist_ok=True)
        (self.UPLOAD_DIR / 'audio').mkdir(exist_ok=True)

settings = Settings()

"""Application settings and configuration management."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
env_file = Path(__file__).parent / ".env"
if env_file.exists():
    load_dotenv(env_file)
else:
    load_dotenv(Path(__file__).parent / ".env.example")


class Settings:
    """Application configuration."""

    def __init__(self):
        """Initialize settings from environment variables."""
        # ════════════════════════════════════════════════════════════════════════════════
        # DATABASE
        # ════════════════════════════════════════════════════════════════════════════════
        self.DATABASE_URL = os.getenv(
            "DATABASE_URL",
            "sqlite:///./mining.db"
        )

        # ════════════════════════════════════════════════════════════════════════════════
        # API CONFIGURATION
        # ════════════════════════════════════════════════════════════════════════════════
        self.API_TITLE = "Feature Selection Mining API"
        self.API_VERSION = "2.0.0"
        self.API_HOST = os.getenv("API_HOST", "0.0.0.0")
        self.API_PORT = int(os.getenv("API_PORT", "8000"))
        self.API_DOCS_URL = "/api/docs"
        self.API_OPENAPI_URL = "/api/openapi.json"
        self.ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

        # ════════════════════════════════════════════════════════════════════════════════
        # FILE STORAGE
        # ════════════════════════════════════════════════════════════════════════════════
        self.UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
        self.DATASETS_DIR = f"{self.UPLOAD_DIR}/datasets"
        self.EXPORTS_DIR = f"{self.UPLOAD_DIR}/exports"

        # Create directories if they don't exist
        os.makedirs(self.DATASETS_DIR, exist_ok=True)
        os.makedirs(self.EXPORTS_DIR, exist_ok=True)

        # ════════════════════════════════════════════════════════════════════════════════
        # RETENTION POLICIES
        # ════════════════════════════════════════════════════════════════════════════════
        self.DATASET_EXPIRATION_DAYS = int(os.getenv("DATASET_EXPIRATION_DAYS", "7"))
        self.EXPORT_EXPIRATION_HOURS = int(os.getenv("EXPORT_EXPIRATION_HOURS", "24"))

        # ════════════════════════════════════════════════════════════════════════════════
        # JOB PROCESSING
        # ════════════════════════════════════════════════════════════════════════════════
        self.MAX_CONCURRENT_JOBS = int(os.getenv("MAX_CONCURRENT_JOBS", "10"))
        self.JOB_TIMEOUT_SECONDS = int(os.getenv("JOB_TIMEOUT_SECONDS", "300"))

        # ════════════════════════════════════════════════════════════════════════════════
        # FEATURE SELECTION LIMITS
        # ════════════════════════════════════════════════════════════════════════════════
        self.MAX_FEATURES_TO_SELECT = int(os.getenv("MAX_FEATURES_TO_SELECT", "100"))
        self.MIN_DATASET_ROWS = int(os.getenv("MIN_DATASET_ROWS", "10"))
        self.MAX_DATASET_SIZE_MB = int(os.getenv("MAX_DATASET_SIZE_MB", "500"))

        # ════════════════════════════════════════════════════════════════════════════════
        # VALIDATION
        # ════════════════════════════════════════════════════════════════════════════════
        self.VALIDATION_LEVEL = os.getenv("VALIDATION_LEVEL", "moderate")  # strict, moderate, permissive

        # ════════════════════════════════════════════════════════════════════════════════
        # ML MODELS
        # ════════════════════════════════════════════════════════════════════════════════
        self.RANDOM_STATE = int(os.getenv("RANDOM_STATE", "42"))
        self.TEST_SIZE = float(os.getenv("TEST_SIZE", "0.2"))
        self.N_JOBS = int(os.getenv("N_JOBS", "-1"))  # -1 = use all cores

    def validate(self):
        """Validate critical settings on startup."""
        if not self.DATABASE_URL:
            raise ValueError("DATABASE_URL must be configured")

        if self.MIN_DATASET_ROWS < 5:
            raise ValueError("MIN_DATASET_ROWS must be at least 5")

        if not (0 < self.TEST_SIZE < 1):
            raise ValueError("TEST_SIZE must be between 0 and 1")

        print(f"✓ Configuration loaded: {self.ENVIRONMENT} mode")
        print(f"✓ Database: {self.DATABASE_URL.split('@')[-1] if '@' in self.DATABASE_URL else 'SQLite'}")
        print(f"✓ Upload directory: {self.UPLOAD_DIR}")


settings = Settings()

# Validate on import
try:
    settings.validate()
except ValueError as e:
    print(f"⚠️  Configuration warning: {e}")

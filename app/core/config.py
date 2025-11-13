"""
Core configuration module for the application.
"""

from pydantic_settings import BaseSettings
from typing import List
import logging
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application settings
    app_name: str = "document-processor"
    app_version: str = "1.0.0"
    debug: bool = False
    port: int = 8000

    # API Configuration
    api_key: str = "759852"
    max_file_size: int = 52428800  # 50MB in bytes

    # Processing Configuration
    dpi_target: int = 1200
    dpi_minimum: int = 600
    output_format: str = "PNG"
    color_mode: str = "L"  # Grayscale (8-bit) para melhor OCR com Tesseract
    quality: int = 95  # Qualidade PNG (relevante para otimização)

    # Storage Configuration
    upload_path: str = "documents"
    processed_path: str = "documents_processed"
    cleanup_hours: int = 48

    # Security Configuration
    cors_origins: List[str] = ["http://java-service:8080", "http://localhost:3000"]

    # Logging Configuration
    log_level: str = "INFO"
    log_format: str = "json"

    # JWT Configuration
    secret_key: str = "759852"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Rate Limiting
    rate_limit_enabled: bool = True
    rate_limit_per_minute: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = False

    def get_project_root(self) -> str:
        """Get the project root directory."""
        # Get the directory where this config file is located
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # Go up two levels: app/core -> app -> project_root
        project_root = os.path.dirname(os.path.dirname(current_dir))
        return project_root

    def get_upload_path(self) -> str:
        """Get absolute path for uploads directory."""
        return os.path.join(self.get_project_root(), self.upload_path)

    def get_processed_path(self) -> str:
        """Get absolute path for processed files directory."""
        return os.path.join(self.get_project_root(), self.processed_path)


settings = Settings()


def setup_logging():
    """Configure logging for the application."""
    log_level = getattr(logging, settings.log_level.upper())

    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    return logging.getLogger(__name__)


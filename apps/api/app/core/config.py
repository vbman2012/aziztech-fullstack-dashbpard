"""
Core configuration module using Pydantic Settings.
Follows Single Responsibility Principle - handles only configuration.
"""

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Application
    PROJECT_NAME: str = "Management System API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = False

    # CORS
    ALLOWED_ORIGINS: list[str] = Field(
        default=["http://localhost:3000","http://localhost:3002", "http://localhost:5173"],
        description="List of allowed origins for CORS",
    )

    # Security
    SECRET_KEY: str = Field(..., description="Secret key for JWT encoding")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database
    DATABASE_URL: str = Field(
        default="sqlite:///./pdf_services.db", description="Database connection URL"
    )

    # File uploads
    UPLOAD_DIR: str = Field(default="uploads", description="Directory for file uploads")
    MAX_UPLOAD_SIZE: int = Field(default=10 * 1024 * 1024, description="Max upload size in bytes")

    # Superuser (for initial setup)
    FIRST_SUPERUSER_EMAIL: str = Field(
        default="admin@pdfservices.com", description="Initial superuser email"
    )
    FIRST_SUPERUSER_PASSWORD: str = Field(
        default="changeme123", description="Initial superuser password"
    )

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: str | list[str]) -> list[str]:
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=True, extra="ignore"
    )


# Global settings instance
settings = Settings()

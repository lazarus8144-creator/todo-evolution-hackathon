"""
SP-T006: Application configuration using Pydantic BaseSettings

Loads all configuration from environment variables per constitutional principle VIII.
All secrets (DATABASE_URL, JWT_SECRET) must come from environment, never hardcoded.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    All configuration follows environment-based config principle.
    Secrets are never hardcoded and must be provided via .env file or environment.
    """

    # Database Configuration
    database_url: str

    # JWT Authentication Configuration
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 30

    # CORS Configuration
    api_cors_origins: str = "http://localhost:3000"

    # Application Environment
    environment: str = "development"

    # Server Configuration (optional)
    host: str = "0.0.0.0"
    port: int = 8000

    # Logging Configuration
    log_level: str = "INFO"

    # Phase 3: Groq AI Configuration
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_max_tokens: int = 1024
    groq_temperature: float = 0.7

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS origins from comma-separated string to list."""
        return [origin.strip() for origin in self.api_cors_origins.split(",")]


# Global settings instance
# This will be imported throughout the application
settings = Settings()

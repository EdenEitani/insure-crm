from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Application
    app_name: str = "Insurance CRM API"
    debug: bool = False

    # Database
    database_url: str

    # Security
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60 * 24  # 24 hours

    # AI Services
    # Ollama (Local LLM)
    ollama_url: str = "http://host.docker.internal:11434"  # Default to Mac host from Docker
    ollama_model: str = "llama3.1"  # Default model

    # Legacy: Anthropic (now optional)
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None  # For embeddings if needed

    # File Storage (S3/MinIO)
    s3_endpoint_url: Optional[str] = None  # For MinIO
    s3_access_key: str
    s3_secret_key: str
    s3_bucket_name: str = "insure-crm-files"
    s3_region: str = "us-east-1"

    # CORS
    cors_origins: str = "http://localhost:3000,http://localhost:3001"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]


# Global settings instance
settings = Settings()

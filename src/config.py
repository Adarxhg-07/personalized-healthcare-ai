"""
Core configuration for the Personalized Healthcare AI Recommender system.
"""

from typing import List, Optional

from pydantic import Field, computed_field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with Pydantic validation."""

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )

    # Database settings
    db_user: str = Field(default="root")
    db_password: str = Field(default="root")
    db_host: str = Field(default="localhost")
    db_port: int = Field(default=3306)
    db_name: str = Field(default="healthcare_ai")
    db_pool_size: int = Field(default=10)
    db_max_overflow: int = Field(default=20)

    # API settings
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)
    api_workers: int = Field(default=1)
    api_reload: bool = Field(default=False)
    api_docs_enabled: bool = Field(default=True)

    # Frontend settings
    frontend_host: str = Field(default="0.0.0.0")
    frontend_port: int = Field(default=8501)

    # ML settings
    model_path: str = Field(default="./models")
    feature_pipeline_path: str = Field(default="./models/feature_pipeline.pkl")
    risk_model_path: str = Field(default="./models/risk_model.pkl")
    causal_model_path: str = Field(default="./models/causal_model.pkl")
    ranking_model_path: str = Field(default="./models/ranking_model.pkl")

    # Logging settings
    log_level: str = Field(default="INFO")
    log_format: str = Field(default="json")

    # Security settings
    secret_key: str = Field(default="dev-secret-key-change-in-production")
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30)
    allowed_origins: List[str] = Field(default_factory=lambda: ["http://localhost:8501"])
    allowed_hosts: List[str] = Field(default_factory=lambda: ["127.0.0.1", "localhost"])

    @model_validator(mode="after")
    def validate_secret_key_strength(self):
        """Reject weak secret keys in production mode."""
        if not self.debug:
            weak_markers = ["change", "dev-", "test-", "your-", "secret-key"]
            if any(marker in self.secret_key.lower() for marker in weak_markers):
                raise ValueError(
                    "SECRET_KEY contains a default/weak value. "
                    "Set a strong, random SECRET_KEY for production."
                )
            if len(self.secret_key) < 32:
                raise ValueError("SECRET_KEY must be at least 32 characters in production.")
        return self

    # External services
    redis_url: Optional[str] = Field(default=None)
    sentry_dsn: Optional[str] = Field(default=None)

    # Application settings
    app_name: str = "Personalized Healthcare AI Recommender"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False)

    @field_validator("allowed_origins", "allowed_hosts", mode="before")
    @classmethod
    def parse_csv_lists(cls, value):
        """Allow comma-separated env values for list settings."""
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @computed_field
    @property
    def database_url(self) -> str:
        """Construct database URL from individual components."""
        if self.debug:
            # Use SQLite for development
            return "sqlite+aiosqlite:///./healthcare_ai.db"
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    @computed_field
    @property
    def api_url(self) -> str:
        """Construct API base URL."""
        host = "localhost" if self.api_host == "0.0.0.0" else self.api_host
        return f"http://{host}:{self.api_port}"

    @computed_field
    @property
    def frontend_url(self) -> str:
        """Construct frontend URL."""
        return f"http://{self.frontend_host}:{self.frontend_port}"


# Global settings instance
settings = Settings()

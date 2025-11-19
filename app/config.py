"""Application configuration management"""
import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings
from functools import lru_cache
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """
    Application settings with validation.
    All settings can be overridden via environment variables or .env file.
    """
    
    # Database Configuration
    DATABASE_URL: str = Field(
        default=os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/fitness_app"),
        description="Async database connection URL"
    )
    DATABASE_URL_SYNC: str = Field(
        default=os.getenv("DATABASE_URL_SYNC", "postgresql://postgres:postgres@localhost:5432/fitness_app"),
        description="Sync database connection URL (for Alembic migrations)"
    )
    
    # OpenAI Configuration
    OPENAI_API_KEY: Optional[str] = Field(
        default=os.getenv("OPENAI_API_KEY"),
        description="OpenAI API key (optional - uses simulation mode if not provided)"
    )
    OPENAI_MODEL: str = Field(
        default=os.getenv("OPENAI_MODEL", "gpt-4"),
        description="OpenAI model to use for chat"
    )
    
    # Authentication Configuration
    JWT_SECRET_KEY: str = Field(
        default=os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production"),
        description="Secret key for JWT token signing (CHANGE IN PRODUCTION!)"
    )
    JWT_ALGORITHM: str = Field(
        default=os.getenv("JWT_ALGORITHM", "HS256"),
        description="Algorithm for JWT token encoding"
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")),
        description="JWT token expiration time in minutes"
    )   
    
    # Application Configuration
    APP_ENV: str = Field(
        default=os.getenv("APP_ENV", "development"),
        description="Application environment (development/production)"
    )
    LOG_LEVEL: str = Field(
        default=os.getenv("LOG_LEVEL", "INFO"),
        description="Logging level (DEBUG/INFO/WARNING/ERROR)"
    )
    APP_NAME: str = Field(
        default=os.getenv("APP_NAME", "Fitness Coaching API"),
        description="Application name"
    )
    VERSION: str = Field(
        default=os.getenv("VERSION", "1.0.0"),
        description="Application version"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"  # Ignore extra fields in .env


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


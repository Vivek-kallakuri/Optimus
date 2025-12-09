"""
Application configuration using Pydantic settings.
Loads from environment variables with .env file support.
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # App settings
    app_name: str = "Personal Finance Journal"
    debug: bool = True
    
    # Database
    database_url: str = "sqlite:///./data/journal.db"
    
    # OpenAI
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"  # Cost-effective for parsing
    openai_temperature: float = 0.1  # Low temperature for consistent parsing
    
    # Default user (single-user mode)
    default_user_id: int = 1
    
    # CORS
    cors_origins: list = ["http://localhost:5173", "http://127.0.0.1:5173"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()

# Ensure data directory exists
os.makedirs("data", exist_ok=True)
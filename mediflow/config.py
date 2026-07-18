"""
Configuration module for MediFlow
"""

import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central configuration for MediFlow application"""

    # API Keys
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    
    # Model Configuration
    VISION_MODEL: str = "claude-3-5-sonnet-20241022"
    
    # Document Processing
    MAX_FILE_SIZE_MB: int = 50
    SUPPORTED_FORMATS: tuple = (".pdf", ".jpg", ".jpeg", ".png", ".gif", ".webp")
    
    # Conflict Detection
    CONFLICT_SEVERITY_LEVELS: dict = {
        "critical": 3,
        "high": 2,
        "moderate": 1,
        "low": 0,
    }
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate(cls) -> None:
        """Validate required configuration"""
        if not cls.ANTHROPIC_API_KEY:
            raise ValueError(
                "ANTHROPIC_API_KEY environment variable is required. "
                "Set it in your .env file or environment."
            )
    
    @classmethod
    def get_model_config(cls) -> dict:
        """Get model configuration for Claude API calls"""
        return {
            "model": cls.VISION_MODEL,
            "max_tokens": 2048,
        }

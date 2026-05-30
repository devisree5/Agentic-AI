"""
Configuration module for the Agentic AI Code Tutor.
Manages environment variables and API settings.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration settings."""
    
    # =========================
    # Primary API (Bytez)
    # =========================
    BYTEZ_API_KEY: str = os.getenv("BYTEZ_API_KEY2")
    BYTEZ_MODEL: str = os.getenv("BYTEZ_MODEL", "google/gemini-2.5-flash")
    
    # =========================
    # Fallback API
    # =========================
    FALLBACK_API_KEY: str = os.getenv("BYTEZ_API_KEY2")
    FALLBACK_MODEL: str = os.getenv("FALLBACK_MODEL", "google/gemini-2.5-flash")
    
    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # LLM Configuration
    TEMPERATURE: float = 0.3
    MAX_TOKENS: int = 2048
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that required configuration is present."""
        if not cls.BYTEZ_API_KEY and not cls.FALLBACK_API_KEY:
            print("❌ No API keys found (Bytez or Fallback required)")
            return False
        
        if not cls.BYTEZ_API_KEY:
            print("⚠️ BYTEZ_API_KEY missing, fallback will be used")
        
        return True


# Export config instance
config = Config()
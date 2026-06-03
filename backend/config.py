"""
Configuration module — loads and validates all environment variables.
Single source of truth for application settings.
"""

import os
from dotenv import load_dotenv

# Load .env first; if it doesn't exist, fall back to .env.example
env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
env_example_path = os.path.join(os.path.dirname(__file__), "..", ".env.example")

if os.path.exists(env_path):
    load_dotenv(env_path)
else:
    load_dotenv(env_example_path)


class Settings:
    """Application settings loaded from environment variables."""

    # ── AI APIs ──
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    # ── LangChain Dynamic Model Selection ──
    IMAGE_DESC_PROVIDER: str = os.getenv("IMAGE_DESC_PROVIDER", "google")
    IMAGE_DESC_MODEL: str = os.getenv("IMAGE_DESC_MODEL", "gemini-1.5-flash")

    CODE_GEN_PROVIDER: str = os.getenv("CODE_GEN_PROVIDER", "anthropic")
    CODE_GEN_MODEL: str = os.getenv("CODE_GEN_MODEL", "claude-sonnet-4-20250514")

    EMBEDDING_PROVIDER: str = os.getenv("EMBEDDING_PROVIDER", "openai")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

    # ── Vector Database ──
    PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "")
    PINECONE_ENV: str = os.getenv("PINECONE_ENV", "us-east-1")
    PINECONE_INDEX_NAME: str = os.getenv("PINECONE_INDEX_NAME", "liquid-improvements")

    # ── File Storage ──
    S3_BUCKET_NAME: str = os.getenv("S3_BUCKET_NAME", "")
    S3_REGION: str = os.getenv("S3_REGION", "ap-south-1")
    AWS_ACCESS_KEY_ID: str = os.getenv("AWS_ACCESS_KEY_ID", "")
    AWS_SECRET_ACCESS_KEY: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")
    S3_ENDPOINT_URL: str | None = os.getenv("S3_ENDPOINT_URL")  # For Cloudflare R2

    # ── Database ──
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/liquid_gen")
    if DATABASE_URL.startswith("postgresql://"):
        DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+pg8000://", 1)

    # ── Application ──
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
    SYSTEM_PROMPT_VERSION: str = os.getenv("SYSTEM_PROMPT_VERSION", "v2_0")
    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

    # ── Cost Tracking ──
    ENABLE_COST_TRACKING: bool = os.getenv("ENABLE_COST_TRACKING", "true").lower() == "true"
    MAX_COST_PER_JOB_USD: float = float(os.getenv("MAX_COST_PER_JOB_USD", "2.00"))
    COST_ALERT_THRESHOLD_USD: float = float(os.getenv("COST_ALERT_THRESHOLD_USD", "10.00"))

    def validate(self) -> list[str]:
        """Validate required settings. Returns list of missing variable names."""
        # TODO: Check each required key and return missing ones
        pass

    def validate_or_warn(self) -> None:
        """Print warnings for missing config but don't crash."""
        # TODO: Call validate() and print warnings
        pass


settings = Settings()

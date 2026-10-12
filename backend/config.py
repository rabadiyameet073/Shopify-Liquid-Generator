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
    load_dotenv(env_path, override=True)
else:
    load_dotenv(env_example_path, override=True)


def _clean_env(value: str | None) -> str:
    """Strip whitespace and inline comments from .env values."""
    if not value:
        return ""
    cleaned = value.strip()
    if " #" in cleaned:
        cleaned = cleaned.split(" #", 1)[0].strip()
    return cleaned


class Settings:
    """Application settings loaded from environment variables."""

    # ── AI APIs ──
    GEMINI_API_KEY: str = _clean_env(os.getenv("GEMINI_API_KEY", ""))
    OPENAI_API_KEY: str = _clean_env(os.getenv("OPENAI_API_KEY", ""))
    ANTHROPIC_API_KEY: str = _clean_env(os.getenv("ANTHROPIC_API_KEY", ""))
    HUGGINGFACE_API_KEY: str = _clean_env(os.getenv("HUGGINGFACE_API_KEY", ""))

    # ── LangChain Dynamic Model Selection ──
    IMAGE_DESC_PROVIDER: str = os.getenv("IMAGE_DESC_PROVIDER", "huggingface")
    IMAGE_DESC_MODEL: str = os.getenv("IMAGE_DESC_MODEL", "Salesforce/blip2-opt-2.7b")

    CODE_GEN_PROVIDER: str = os.getenv("CODE_GEN_PROVIDER", "openai")
    CODE_GEN_MODEL: str = os.getenv("CODE_GEN_MODEL", "gpt-4o")

    EMBEDDING_PROVIDER: str = os.getenv("EMBEDDING_PROVIDER", "huggingface")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

    # IDE side chat: Hugging Face (free tier) for conversational reply; Gemini for code edits
    EDITOR_CHAT_PROVIDER: str = os.getenv("EDITOR_CHAT_PROVIDER", "huggingface")
    EDITOR_CHAT_MODEL: str = os.getenv(
        "EDITOR_CHAT_MODEL",
        "HuggingFaceH4/zephyr-7b-beta",
    )
    EDITOR_CODE_PROVIDER: str = os.getenv("EDITOR_CODE_PROVIDER", "openai")
    EDITOR_CODE_MODEL: str = os.getenv("EDITOR_CODE_MODEL", "")  # empty → CODE_GEN_MODEL

    # ── Vector Database ──
    PGVECTOR_COLLECTION_NAME: str = os.getenv("PGVECTOR_COLLECTION_NAME", "liquid_improvements")

    # ── File Storage ──
    S3_BUCKET_NAME: str = os.getenv("S3_BUCKET_NAME", "")
    S3_REGION: str = os.getenv("S3_REGION", "ap-south-1")
    AWS_ACCESS_KEY_ID: str = os.getenv("AWS_ACCESS_KEY_ID", "")
    AWS_SECRET_ACCESS_KEY: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")
    S3_ENDPOINT_URL: str | None = os.getenv("S3_ENDPOINT_URL")  # For Cloudflare R2

    # ── Database ──
    DATABASE_URL: str = ""

    # ── Application ──
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
    SYSTEM_PROMPT_VERSION: str = os.getenv("SYSTEM_PROMPT_VERSION", "v2_0")
    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

    # ── Cost Tracking ──
    ENABLE_COST_TRACKING: bool = os.getenv("ENABLE_COST_TRACKING", "true").lower() == "true"
    MAX_COST_PER_JOB_USD: float = float(os.getenv("MAX_COST_PER_JOB_USD", "2.00"))
    COST_ALERT_THRESHOLD_USD: float = float(os.getenv("COST_ALERT_THRESHOLD_USD", "10.00"))

    def __init__(self):
        """Initialize settings with proper DATABASE_URL driver prefix."""
        import urllib.parse
        raw_db_url = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/liquid_gen")
        # Replace driver prefix for pg8000 compatibility
        if raw_db_url.startswith("postgresql://"):
            raw_db_url = raw_db_url.replace("postgresql://", "postgresql+pg8000://", 1)
        
        # Decode the database name (path) part of the URL because pg8000 does not auto-decode it
        try:
            parsed = urllib.parse.urlsplit(raw_db_url)
            decoded_path = urllib.parse.unquote(parsed.path)
            raw_db_url = urllib.parse.urlunsplit((
                parsed.scheme,
                parsed.netloc,
                decoded_path,
                parsed.query,
                parsed.fragment
            ))
        except Exception:
            pass
            
        self.DATABASE_URL = raw_db_url

    def validate(self) -> list[str]:
        """Validate required settings. Returns list of missing variable names."""
        missing = []
        
        # At least one AI provider must be configured
        has_any_ai_key = False
        
        if self.GEMINI_API_KEY and self.GEMINI_API_KEY not in ("", "your-key-here", "your-gemini-api-key"):
            has_any_ai_key = True
        if self.HUGGINGFACE_API_KEY and self.HUGGINGFACE_API_KEY not in ("", "hf_...", "your-huggingface-token"):
            has_any_ai_key = True
        if self.OPENAI_API_KEY and self.OPENAI_API_KEY not in ("", "sk-...", "your-key-here"):
            has_any_ai_key = True
        if self.ANTHROPIC_API_KEY and self.ANTHROPIC_API_KEY not in ("", "sk-ant-...", "your-key-here"):
            has_any_ai_key = True
        
        if not has_any_ai_key:
            missing.append("AI_API_KEY (at least one of GEMINI_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY)")
        
        # Check provider-specific keys based on configured providers
        uses_google = (
            self.IMAGE_DESC_PROVIDER.strip().lower() in ("google", "gemini")
            or self.CODE_GEN_PROVIDER.strip().lower() in ("google", "gemini")
            or self.EMBEDDING_PROVIDER.strip().lower() in ("google", "gemini")
            or self.EDITOR_CODE_PROVIDER.strip().lower() in ("google", "gemini")
        )
        if uses_google and not self.GEMINI_API_KEY:
            missing.append("GEMINI_API_KEY (required when using Google/Gemini providers)")

        uses_openai = (
            self.CODE_GEN_PROVIDER.strip().lower() == "openai"
            or self.EDITOR_CODE_PROVIDER.strip().lower() == "openai"
        )
        if uses_openai and (not self.OPENAI_API_KEY or self.OPENAI_API_KEY in ("", "sk-...", "your-key-here")):
            missing.append("OPENAI_API_KEY (required when using OpenAI for code generation)")
        
        uses_hf = (
            self.IMAGE_DESC_PROVIDER.strip().lower() in ("huggingface", "hf")
            or self.EMBEDDING_PROVIDER.strip().lower() in ("huggingface", "hf")
            or self.EDITOR_CHAT_PROVIDER.strip().lower() in ("huggingface", "hf")
        )
        if uses_hf and (not self.HUGGINGFACE_API_KEY or self.HUGGINGFACE_API_KEY in ("", "hf_...", "hf_your-huggingface-token")):
            missing.append("HUGGINGFACE_API_KEY (required when using HuggingFace providers; token needs Inference Providers permission)")
        
        if self.CODE_GEN_PROVIDER == "anthropic" and (not self.ANTHROPIC_API_KEY or self.ANTHROPIC_API_KEY == "sk-ant-..."):
            missing.append("ANTHROPIC_API_KEY (required for CODE_GEN_PROVIDER=anthropic)")
        if self.CODE_GEN_PROVIDER == "openai" and (not self.OPENAI_API_KEY or self.OPENAI_API_KEY == "sk-..."):
            missing.append("OPENAI_API_KEY (required for CODE_GEN_PROVIDER=openai)")
        
        # Database URL (always required)
        if not self.DATABASE_URL or self.DATABASE_URL == "postgresql+pg8000://user:password@localhost:5432/liquid_gen":
            missing.append("DATABASE_URL")
        
        return missing

    def validate_or_warn(self) -> None:
        """Print warnings for missing config but don't crash."""
        missing = self.validate()
        if missing:
            print("\n[CONFIG WARNING] The following settings are missing or use placeholder values:")
            for var in missing:
                print(f"   * {var}")
            print("   -> Update your .env file to fix these.\n")
        else:
            print("[CONFIG OK] All required settings are configured.")

    def provider_key_hint(self, provider: str) -> str:
        """Human-readable env var name for a provider (used in error messages)."""
        p = provider.strip().lower()
        if p in ("google", "gemini"):
            return "GEMINI_API_KEY"
        if p == "openai":
            return "OPENAI_API_KEY"
        if p == "anthropic":
            return "ANTHROPIC_API_KEY"
        if p in ("huggingface", "hf"):
            return "HUGGINGFACE_API_KEY"
        return f"{provider.upper()}_API_KEY"


settings = Settings()

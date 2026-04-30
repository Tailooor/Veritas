"""Application settings loaded from environment / .env file."""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configuration is injected via environment variables or a .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ------------------------------------------------------------------
    # Model selection
    # ------------------------------------------------------------------
    llm_model: str = "openai:gpt-4o"
    use_retries: bool = False

    # ------------------------------------------------------------------
    # Provider API keys
    # ------------------------------------------------------------------
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    google_api_key: Optional[str] = None
    xai_api_key: Optional[str] = None
    mistral_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
    cohere_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    opencode_api_key: Optional[str] = None
    opencode_base_url: Optional[str] = "https://api.opencode.ai/v1"
    nvidia_api_key: Optional[str] = None
    bedrock_access_key: Optional[str] = None
    bedrock_secret_key: Optional[str] = None
    hf_token: Optional[str] = None

    # ------------------------------------------------------------------
    # Optional integrations
    # ------------------------------------------------------------------
    serpapi_key: Optional[str] = None


settings = Settings()

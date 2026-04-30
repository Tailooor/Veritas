"""Provider factory supporting most LLM frontiers via Pydantic AI.

Constructs **explicit** provider instances with API keys pulled from our
`Settings` object (which reads `.env`). This avoids the common pitfall where
Pydantic AI's automatic provider inference looks for raw ``os.environ`` vars
that may not be set even though the key exists in the `.env` file.

When ``USE_RETRIES=true`` we inject an ``AsyncTenacityTransport`` into every
provider that accepts a custom HTTP client.
"""

from __future__ import annotations

import os
import warnings
from typing import Any, Dict, Optional, Tuple, Union

from pydantic_ai.models import Model

from veritas.config import settings


def _retry_client() -> Optional[Any]:
    """Return an httpx.AsyncClient with tenacity retries, or None."""
    if not settings.use_retries:
        return None

    from httpx import AsyncClient, HTTPStatusError
    from tenacity import retry_if_exception_type, stop_after_attempt, wait_exponential

    from pydantic_ai.retries import AsyncTenacityTransport, RetryConfig, wait_retry_after

    transport = AsyncTenacityTransport(
        config=RetryConfig(
            retry=retry_if_exception_type((HTTPStatusError, ConnectionError)),
            wait=wait_retry_after(
                fallback_strategy=wait_exponential(multiplier=1, max=60),
                max_wait=300,
            ),
            stop=stop_after_attempt(5),
            reraise=True,
        ),
        validate_response=lambda response: response.raise_for_status(),
    )
    return AsyncClient(transport=transport)


def _provider_name_and_model() -> tuple[str, str]:
    """Parse ``LLM_MODEL`` into (provider, model_name)."""
    model_str = settings.llm_model.strip()
    # Some users paste strings with a leading '~' from autocomplete; strip it.
    if model_str.startswith("~"):
        model_str = model_str[1:]
    if ":" in model_str:
        provider_name, model_name = model_str.split(":", 1)
    else:
        provider_name = "openai"
        model_name = model_str
    return provider_name.lower(), model_name


def get_active_provider_info() -> Dict[str, Any]:
    """Return a human-readable dict showing what is configured."""
    provider, model_name = _provider_name_and_model()
    key_map = {
        "openai": "openai_api_key",
        "anthropic": "anthropic_api_key",
        "google": "google_api_key",
        "xai": "xai_api_key",
        "mistral": "mistral_api_key",
        "groq": "groq_api_key",
        "cohere": "cohere_api_key",
        "openrouter": "openrouter_api_key",
        "opencode": "opencode_api_key",
        "nvidia": "nvidia_api_key",
        "bedrock": "bedrock_access_key",
        "huggingface": "hf_token",
    }
    key_field = key_map.get(provider)
    key_configured = bool(getattr(settings, key_field, None)) if key_field else False
    return {
        "provider": provider,
        "model": f"{provider}:{model_name}",
        "api_key_configured": key_configured,
        "retries_enabled": settings.use_retries,
    }


def get_model() -> Union[str, Model]:
    """Return an explicit Pydantic AI model instance with API keys from settings."""
    provider_name, model_name = _provider_name_and_model()
    client = _retry_client()

    # Helper to conditionally inject http_client
    def with_client(kwargs: Dict[str, Any]) -> Dict[str, Any]:
        if client is not None:
            kwargs["http_client"] = client
        return kwargs

    # ------------------------------------------------------------------
    # OpenAI
    # ------------------------------------------------------------------
    if provider_name == "openai":
        try:
            from pydantic_ai.models.openai import OpenAIChatModel
            from pydantic_ai.providers.openai import OpenAIProvider

            pk: Dict[str, Any] = {}
            if settings.openai_api_key:
                pk["api_key"] = settings.openai_api_key
            return OpenAIChatModel(
                model_name,
                provider=OpenAIProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"OpenAI provider not installed: {exc}")

    # ------------------------------------------------------------------
    # Anthropic
    # ------------------------------------------------------------------
    if provider_name == "anthropic":
        try:
            from pydantic_ai.models.anthropic import AnthropicModel
            from pydantic_ai.providers.anthropic import AnthropicProvider

            pk = {}
            if settings.anthropic_api_key:
                pk["api_key"] = settings.anthropic_api_key
            return AnthropicModel(
                model_name,
                provider=AnthropicProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"Anthropic provider not installed: {exc}")

    # ------------------------------------------------------------------
    # Google (Gemini API)
    # ------------------------------------------------------------------
    if provider_name == "google":
        try:
            from pydantic_ai.models.google import GoogleModel
            from pydantic_ai.providers.google import GoogleProvider

            pk = {}
            if settings.google_api_key:
                pk["api_key"] = settings.google_api_key
            return GoogleModel(
                model_name,
                provider=GoogleProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"Google provider not installed: {exc}")

    # ------------------------------------------------------------------
    # xAI
    # ------------------------------------------------------------------
    if provider_name == "xai":
        try:
            from pydantic_ai.models.xai import XaiModel
            from pydantic_ai.providers.xai import XaiProvider

            pk = {}
            if settings.xai_api_key:
                pk["api_key"] = settings.xai_api_key
            return XaiModel(
                model_name,
                provider=XaiProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"xAI provider not installed: {exc}")

    # ------------------------------------------------------------------
    # Mistral
    # ------------------------------------------------------------------
    if provider_name == "mistral":
        try:
            from pydantic_ai.models.mistral import MistralModel
            from pydantic_ai.providers.mistral import MistralProvider

            pk = {}
            if settings.mistral_api_key:
                pk["api_key"] = settings.mistral_api_key
            return MistralModel(
                model_name,
                provider=MistralProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"Mistral provider not installed: {exc}")

    # ------------------------------------------------------------------
    # Groq
    # ------------------------------------------------------------------
    if provider_name == "groq":
        try:
            from pydantic_ai.models.groq import GroqModel
            from pydantic_ai.providers.groq import GroqProvider

            pk = {}
            if settings.groq_api_key:
                pk["api_key"] = settings.groq_api_key
            return GroqModel(
                model_name,
                provider=GroqProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"Groq provider not installed: {exc}")

    # ------------------------------------------------------------------
    # Cohere
    # ------------------------------------------------------------------
    if provider_name == "cohere":
        try:
            from pydantic_ai.models.cohere import CohereModel
            from pydantic_ai.providers.cohere import CohereProvider

            pk = {}
            if settings.cohere_api_key:
                pk["api_key"] = settings.cohere_api_key
            return CohereModel(
                model_name,
                provider=CohereProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"Cohere provider not installed: {exc}")

    # ------------------------------------------------------------------
    # OpenRouter
    # ------------------------------------------------------------------
    if provider_name == "openrouter":
        # Try dedicated OpenRouterProvider first (newer pydantic-ai versions)
        try:
            from pydantic_ai.providers.openrouter import OpenRouterProvider
            from pydantic_ai.models.openai import OpenAIChatModel

            pk = {}
            if settings.openrouter_api_key:
                pk["api_key"] = settings.openrouter_api_key
            return OpenAIChatModel(
                model_name,
                provider=OpenRouterProvider(**with_client(pk)),
            )
        except ImportError:
            pass  # fallback to generic OpenAIProvider

        try:
            from pydantic_ai.models.openai import OpenAIChatModel
            from pydantic_ai.providers.openai import OpenAIProvider

            pk = {"base_url": "https://openrouter.ai/api/v1"}
            if settings.openrouter_api_key:
                pk["api_key"] = settings.openrouter_api_key
            return OpenAIChatModel(
                model_name,
                provider=OpenAIProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"OpenRouter support not available: {exc}")

    # ------------------------------------------------------------------
    # OpenCode (OpenAI-compatible endpoint)
    # ------------------------------------------------------------------
    if provider_name == "opencode":
        try:
            from pydantic_ai.models.openai import OpenAIChatModel
            from pydantic_ai.providers.openai import OpenAIProvider

            pk = {"base_url": settings.opencode_base_url or "https://api.opencode.ai/v1"}
            if settings.opencode_api_key:
                pk["api_key"] = settings.opencode_api_key
            return OpenAIChatModel(
                model_name,
                provider=OpenAIProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"OpenCode support not available: {exc}")

    # ------------------------------------------------------------------
    # NVIDIA NIM (OpenAI-compatible endpoint)
    # ------------------------------------------------------------------
    if provider_name == "nvidia":
        try:
            from pydantic_ai.models.openai import OpenAIChatModel
            from pydantic_ai.providers.openai import OpenAIProvider

            pk = {"base_url": "https://integrate.api.nvidia.com/v1"}
            if settings.nvidia_api_key:
                pk["api_key"] = settings.nvidia_api_key
            return OpenAIChatModel(
                model_name,
                provider=OpenAIProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"NVIDIA NIM support not available: {exc}")

    # ------------------------------------------------------------------
    # Hugging Face
    # ------------------------------------------------------------------
    if provider_name == "huggingface":
        try:
            from pydantic_ai.models.huggingface import HuggingFaceModel
            from pydantic_ai.providers.huggingface import HuggingFaceProvider

            pk = {}
            if settings.hf_token:
                pk["api_key"] = settings.hf_token
            return HuggingFaceModel(
                model_name,
                provider=HuggingFaceProvider(**with_client(pk)),
            )
        except ImportError as exc:
            warnings.warn(f"HuggingFace provider not installed: {exc}")

    # ------------------------------------------------------------------
    # AWS Bedrock (uses boto3, not httpx)
    # ------------------------------------------------------------------
    if provider_name == "bedrock":
        try:
            from pydantic_ai.models.bedrock import BedrockConverseModel
        except ImportError as exc:
            warnings.warn(f"Bedrock provider not installed: {exc}")
            # fall through to raw-string fallback
        else:
            # Map our custom env vars to the standard AWS env vars
            # so boto3 can pick them up automatically.
            if settings.bedrock_access_key:
                os.environ.setdefault(
                    "AWS_ACCESS_KEY_ID", settings.bedrock_access_key
                )
            if settings.bedrock_secret_key:
                os.environ.setdefault(
                    "AWS_SECRET_ACCESS_KEY", settings.bedrock_secret_key
                )
            return BedrockConverseModel(model_name)

    # ------------------------------------------------------------------
    # Fallback: return raw string and let Pydantic AI attempt resolution.
    # For this to work the user must have the matching standard env var
    # exported in their shell (e.g. OPENAI_API_KEY).
    # ------------------------------------------------------------------
    warnings.warn(
        f"Provider '{provider_name}' is not explicitly wired in veritas/providers.py. "
        f"Falling back to raw model string '{settings.llm_model}'. "
        f"If authentication fails, export the provider's API key as a standard "
        f"environment variable or add explicit wiring to providers.py."
    )
    return settings.llm_model


async def test_connection() -> Tuple[bool, str]:
    """Send a cheap test request to verify the configured API key works.

    Returns (ok, message)."""
    info = get_active_provider_info()
    if not info["api_key_configured"]:
        return False, f"No API key configured for provider '{info['provider']}'. Check your .env file."

    try:
        from pydantic_ai import Agent

        model = get_model()
        agent = Agent(model)
        result = await agent.run("Say 'OK' and nothing else.")
        return True, f"Connection OK — provider '{info['provider']}' responded successfully."
    except Exception as exc:
        # Normalise common errors to human-readable messages
        err_str = str(exc).lower()
        if "401" in err_str or "unauthorized" in err_str or "not found" in err_str:
            return False, (
                f"Authentication failed for '{info['provider']}'. "
                f"Your API key is invalid or expired. "
                f"Please check your .env file."
            )
        if "429" in err_str or "rate limit" in err_str:
            return False, f"Rate-limited by '{info['provider']}'. Wait a moment and try again."
        if "connection" in err_str or "timeout" in err_str:
            return False, f"Network error connecting to '{info['provider']}': {exc}"
        return False, f"Unexpected error from '{info['provider']}': {exc}"

"""Configurable LLM provider router supporting 'ollama' and 'gemini'."""

import os
from typing import Optional, Tuple

from ai.gemini_client import (
    GeminiConfigurationError,
    GeminiConnectionError,
    check_gemini_health,
    generate_gemini_response,
)
from ai.ollama_client import (
    OllamaConnectionError,
    check_ollama_health,
    generate_chat_response as generate_ollama_response,
)
from config import config

SUPPORTED_PROVIDERS = ("ollama", "gemini")

LLMProviderError = (
    OllamaConnectionError,
    GeminiConfigurationError,
    GeminiConnectionError,
    ValueError,
)


def get_active_provider() -> str:
    """Return the configured active LLM provider ('ollama' or 'gemini')."""
    provider = (os.getenv("LLM_PROVIDER") or config.llm_provider or "ollama").strip().lower()
    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError(
            f"Unsupported LLM_PROVIDER '{provider}'. Expected one of: {', '.join(SUPPORTED_PROVIDERS)}."
        )
    return provider


def get_active_model_name() -> str:
    """Return the active model identifier for the selected provider."""
    provider = get_active_provider()
    if provider == "gemini":
        return (os.getenv("GEMINI_MODEL") or config.gemini.model).strip()
    return (os.getenv("OLLAMA_MODEL") or config.ollama.model).strip()


def validate_provider_config() -> None:
    """Validate active LLM provider configuration at startup."""
    provider = get_active_provider()
    if provider == "gemini":
        ok, msg = check_gemini_health()
        if not ok:
            raise GeminiConfigurationError(msg)


def check_llm_health() -> Tuple[bool, str]:
    """Check health of whichever LLM provider is currently configured."""
    try:
        provider = get_active_provider()
    except ValueError as exc:
        return False, str(exc)

    if provider == "gemini":
        return check_gemini_health()
    return check_ollama_health()


def generate_llm_response(
    system_prompt: str,
    user_prompt: str,
    temperature: Optional[float] = None,
    model: Optional[str] = None,
) -> str:
    """Route LLM inference to the active provider without silent fallback."""
    provider = get_active_provider()
    if provider == "gemini":
        return generate_gemini_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            model=model,
        )
    return generate_ollama_response(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=temperature,
        model=model,
    )

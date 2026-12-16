"""Google Gemini API client wrapper using the official google-genai SDK."""

import logging
import os
import time
from typing import Optional, Tuple

from google import genai
from google.genai import types

from config import config

logger = logging.getLogger(__name__)


class GeminiConfigurationError(RuntimeError):
    """Raised when GEMINI_API_KEY or GEMINI_MODEL is missing or invalid."""


class GeminiConnectionError(RuntimeError):
    """Raised when a Gemini API request fails after retries."""


def _resolve_api_key() -> str:
    return (os.getenv("GEMINI_API_KEY") or config.gemini.api_key or "").strip()


def _resolve_model(model: Optional[str] = None) -> str:
    resolved = (model or os.getenv("GEMINI_MODEL") or config.gemini.model or "").strip()
    if not resolved:
        raise GeminiConfigurationError("GEMINI_MODEL is not configured.")
    return resolved


def get_gemini_client() -> genai.Client:
    """Initialize a Google Gen AI Client only when Gemini is requested."""
    api_key = _resolve_api_key()
    if not api_key:
        raise GeminiConfigurationError(
            "GEMINI_API_KEY is missing. Set GEMINI_API_KEY in your .env or environment."
        )
    timeout_ms = int(config.gemini.timeout_seconds * 1000)
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=timeout_ms),
    )


def check_gemini_health() -> Tuple[bool, str]:
    """Verify Gemini configuration without consuming API quota."""
    api_key = _resolve_api_key()
    model_name = (os.getenv("GEMINI_MODEL") or config.gemini.model or "").strip()
    if not api_key:
        return False, "Gemini API key missing (set GEMINI_API_KEY)"
    if not model_name:
        return False, "Gemini model missing (set GEMINI_MODEL)"
    return True, f"Gemini ready ({model_name})"


def _is_transient_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(
        token in msg
        for token in ("429", "503", "500", "timeout", "timed out", "temporarily", "unavailable")
    )


def generate_gemini_response(
    system_prompt: str,
    user_prompt: str,
    temperature: Optional[float] = None,
    model: Optional[str] = None,
) -> str:
    """Send a system + user prompt to Google Gemini with retry handling."""
    chosen_model = _resolve_model(model)
    chosen_temp = config.gemini.temperature if temperature is None else temperature
    max_retries = max(0, config.gemini.max_retries)

    client = get_gemini_client()
    gen_config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=chosen_temp,
    )

    last_exc: Optional[Exception] = None
    for attempt in range(max_retries + 1):
        try:
            response = client.models.generate_content(
                model=chosen_model,
                contents=user_prompt,
                config=gen_config,
            )
            content = (getattr(response, "text", None) or "").strip()
            if not content:
                raise GeminiConnectionError(
                    f"Gemini ({chosen_model}) returned an empty response."
                )
            return content
        except GeminiConfigurationError:
            raise
        except Exception as exc:
            last_exc = exc
            if attempt < max_retries and _is_transient_error(exc):
                backoff = 0.5 * (2**attempt)
                logger.warning(
                    "Transient Gemini error on attempt %d/%d; retrying in %.1fs.",
                    attempt + 1,
                    max_retries + 1,
                    backoff,
                )
                time.sleep(backoff)
                continue
            break

    logger.error("Gemini inference failed for model '%s'.", chosen_model)
    raise GeminiConnectionError(
        f"Failed to get response from Gemini ({chosen_model}): {type(last_exc).__name__}"
    ) from last_exc


async def generate_gemini_response_async(
    system_prompt: str,
    user_prompt: str,
    temperature: Optional[float] = None,
    model: Optional[str] = None,
) -> str:
    """Async-compatible Gemini generation using google-genai client.aio."""
    chosen_model = _resolve_model(model)
    chosen_temp = config.gemini.temperature if temperature is None else temperature
    client = get_gemini_client()
    gen_config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=chosen_temp,
    )
    try:
        response = await client.aio.models.generate_content(
            model=chosen_model,
            contents=user_prompt,
            config=gen_config,
        )
        content = (getattr(response, "text", None) or "").strip()
        if not content:
            raise GeminiConnectionError(
                f"Gemini ({chosen_model}) returned an empty response."
            )
        return content
    except GeminiConfigurationError:
        raise
    except Exception as exc:
        logger.error("Async Gemini inference failed for model '%s'.", chosen_model)
        raise GeminiConnectionError(
            f"Failed to get response from Gemini ({chosen_model}): {type(exc).__name__}"
        ) from exc

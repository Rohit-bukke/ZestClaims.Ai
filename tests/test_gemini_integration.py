"""Mocked unit & integration tests for Google Gemini provider and provider switching."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from ai.answer_generator import generate_answer
from ai.gemini_client import (
    GeminiConfigurationError,
    GeminiConnectionError,
    generate_gemini_response,
    get_gemini_client,
)
from ai.llm_provider import (
    check_llm_health,
    generate_llm_response,
    get_active_provider,
    validate_provider_config,
)
from ai.sql_generator import generate_sql
from ai.sql_validator import validate_sql
from services.chatbot_service import ask_chatbot


def test_1_gemini_client_initialization(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
    with patch("ai.gemini_client.genai.Client") as mock_client_cls:
        client = get_gemini_client()
        mock_client_cls.assert_called_once()
        assert client is mock_client_cls.return_value


def test_2_missing_gemini_api_key_raises_clear_error(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    with pytest.raises(GeminiConfigurationError, match="GEMINI_API_KEY"):
        get_gemini_client()
    with pytest.raises(GeminiConfigurationError):
        validate_provider_config()


def test_3_successful_gemini_response(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.5-flash")
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = SimpleNamespace(
        text="SELECT COUNT(*) FROM synthetic_claims"
    )
    with patch("ai.gemini_client.genai.Client", return_value=mock_client):
        out = generate_gemini_response("sys", "usr")
        assert out == "SELECT COUNT(*) FROM synthetic_claims"


def test_4_gemini_api_failure_does_not_fallback_to_ollama(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = RuntimeError("403 Forbidden")
    with (
        patch("ai.gemini_client.genai.Client", return_value=mock_client),
        patch("ai.llm_provider.generate_ollama_response") as mock_ollama,
    ):
        with pytest.raises(GeminiConnectionError):
            generate_llm_response("sys", "usr")
        mock_ollama.assert_not_called()


def test_5_sql_generation_through_gemini(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = SimpleNamespace(
        text="```sql\nSELECT COUNT(*) AS total_claims FROM synthetic_claims;\n```"
    )
    with patch("ai.gemini_client.genai.Client", return_value=mock_client):
        cleaned_sql, _raw = generate_sql("How many claims are there?")
        assert cleaned_sql == "SELECT COUNT(*) AS total_claims FROM synthetic_claims"


def test_6_sql_validation_after_gemini_generation(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = SimpleNamespace(
        text="SELECT insurance_type, COUNT(*) AS cnt FROM synthetic_claims GROUP BY insurance_type"
    )
    with patch("ai.gemini_client.genai.Client", return_value=mock_client):
        cleaned_sql, _ = generate_sql("Count claims by insurance type")
        validation = validate_sql(cleaned_sql)
        assert validation.is_valid is True
        assert "LIMIT" in (validation.validated_sql or "").upper()


def test_7_answer_generation_through_gemini(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = SimpleNamespace(
        text="There are 1,000 synthetic claims in the database."
    )
    df = pd.DataFrame([{"total_claims": 1000}])
    with patch("ai.gemini_client.genai.Client", return_value=mock_client):
        ans = generate_answer("How many claims?", "SELECT COUNT(*) AS total_claims FROM synthetic_claims", df)
        assert "1,000" in ans
        assert "Verified Database Numbers" in ans


def test_8_ollama_provider_still_working(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    with patch("ai.llm_provider.generate_ollama_response", return_value="ollama-ok") as mock_ol:
        out = generate_llm_response("sys", "usr")
        assert out == "ollama-ok"
        mock_ol.assert_called_once()


def test_9_provider_switching(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    assert get_active_provider() == "ollama"

    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
    assert get_active_provider() == "gemini"
    ok, msg = check_llm_health()
    assert ok is True and "Gemini ready" in msg

    monkeypatch.setenv("LLM_PROVIDER", "invalid_provider")
    with pytest.raises(ValueError, match="Unsupported LLM_PROVIDER"):
        get_active_provider()


def test_10_end_to_end_chatbot_with_gemini(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = [
        SimpleNamespace(text="SELECT COUNT(*) AS total_claims FROM synthetic_claims"),
        SimpleNamespace(text="The database contains 1,000 claims."),
    ]
    with patch("ai.gemini_client.genai.Client", return_value=mock_client):
        res = ask_chatbot("How many total claims are there?")
        assert res.success is True
        assert res.row_count == 1
        assert "1,000" in res.answer

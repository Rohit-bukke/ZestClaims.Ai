"""FastAPI endpoint tests for the ZestClaims AI backend powering the React frontend."""

import sys
from pathlib import Path
from unittest.mock import patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from api import (
    ChatRequest,
    DashboardFilters,
    ar_breakdown,
    chat,
    denial_breakdown,
    filter_options,
    health_check,
    insurance_breakdown,
    rcm_metrics,
    recent_claims,
    status_breakdown,
    weekly_trends,
)
from services.chatbot_service import ChatbotResponse


def test_health_and_filters_endpoints() -> None:
    """Verify /health and /filters return system telemetry and filter options."""
    with patch("api.check_ollama_health", return_value=(False, "Ollama offline (test)")):
        body = health_check()
        assert body["database"]["ok"] is True
        assert body["backend"] == "sqlite"

    f_body = filter_options()
    assert "Medicare" in f_body["insurance_types"]
    assert len(f_body["claim_statuses"]) > 0


def test_filtered_metrics_and_analytics_endpoints() -> None:
    """Verify /metrics and /analytics/* endpoints support unfiltered and filtered queries."""
    base_filters = DashboardFilters(
        insurance_types=None,
        claim_statuses=None,
        start_date=None,
        end_date=None,
    )
    base_metrics = rcm_metrics(filters=base_filters)
    assert base_metrics["total_claims"] == 1000
    assert base_metrics["paid_claims"] > 0

    medicare_filters = DashboardFilters(
        insurance_types=["Medicare"],
        claim_statuses=None,
        start_date=None,
        end_date=None,
    )
    medicare_metrics = rcm_metrics(filters=medicare_filters)
    assert 0 < medicare_metrics["total_claims"] < base_metrics["total_claims"]

    for fn in (
        weekly_trends,
        insurance_breakdown,
        status_breakdown,
        ar_breakdown,
    ):
        data = fn(filters=base_filters)
        assert isinstance(data, list) and len(data) > 0

    denials_data = denial_breakdown(limit=8, filters=base_filters)
    assert isinstance(denials_data, list) and len(denials_data) > 0


def test_recent_claims_search_and_chat_endpoint() -> None:
    """Verify /claims/recent search filtering and /chat pipeline response shape."""
    base_filters = DashboardFilters(
        insurance_types=None,
        claim_statuses=None,
        start_date=None,
        end_date=None,
    )
    claims = recent_claims(limit=5, search_query=None, filters=base_filters)
    assert len(claims) == 5
    target_id = claims[0]["claim_id"]

    filtered_claims = recent_claims(limit=5, search_query=target_id, filters=base_filters)
    assert len(filtered_claims) == 1
    assert filtered_claims[0]["claim_id"] == target_id

    mock_df = pd.DataFrame([{"total_billed": 297191.0, "total_paid": 200754.0}])
    mock_resp = ChatbotResponse(
        success=True,
        question="What is total billed and paid?",
        generated_sql="SELECT 1",
        validated_sql="SELECT 1",
        answer="**Verified Database Numbers:**\n- total_billed: 297,191.00\n\nTotal billed is $297,191.",
        df=mock_df,
        row_count=1,
        execution_time_ms=3.5,
    )
    with patch("api.ask_chatbot", return_value=mock_resp):
        payload = chat(ChatRequest(question="What is total billed and paid?"))
        assert payload["success"] is True
        assert payload["row_count"] == 1
        assert len(payload["rows"]) == 1

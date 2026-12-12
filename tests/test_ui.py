"""Automated frontend & filterable metrics tests for ZestClaims AI."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from services.chatbot_service import ChatbotResponse
from services.metrics_service import (
    get_denial_reason_breakdown,
    get_filter_options,
    get_rcm_summary_metrics,
    get_recent_claims,
)
from ui.dashboard import _kpi_card, _parse_iso_date, _style_altair_chart
from ui.styles import inject_theme_css


def test_filterable_metrics_service() -> None:
    """Verify filter options, filtered KPIs, denial reasons, and claim search."""
    opts = get_filter_options()
    assert len(opts["insurance_types"]) > 0
    assert len(opts["claim_statuses"]) > 0
    assert opts["min_date"] is not None
    assert opts["max_date"] is not None

    all_metrics = get_rcm_summary_metrics()
    assert all_metrics is not None
    assert all_metrics.total_claims == 1000

    medicare_metrics = get_rcm_summary_metrics(insurance_types=["Medicare"])
    assert medicare_metrics is not None
    assert 0 < medicare_metrics.total_claims < all_metrics.total_claims

    denials_df = get_denial_reason_breakdown(limit=5)
    assert not denials_df.empty
    assert len(denials_df) <= 5
    assert {"reason_code", "denied_count", "denied_billed"}.issubset(denials_df.columns)

    recent_df = get_recent_claims(limit=10, insurance_types=["Medicare"])
    assert not recent_df.empty
    assert (recent_df["insurance_type"] == "Medicare").all()

    first_claim_id = str(recent_df.iloc[0]["claim_id"])
    searched_df = get_recent_claims(limit=10, search_query=first_claim_id)
    assert len(searched_df) == 1
    assert str(searched_df.iloc[0]["claim_id"]) == first_claim_id


def test_theme_css_light_and_dark_modes() -> None:
    """Verify inject_theme_css outputs distinct light and dark palettes and sidebar rules."""
    with patch("ui.styles.st.markdown") as mock_md:
        inject_theme_css(dark_mode=False)
        light_css = mock_md.call_args[0][0]
        assert "#F8FAFC" in light_css
        assert "#0F172A" in light_css
        assert '[data-testid="stSidebar"] [data-testid="stAlert"]' in light_css
        assert '[data-testid="stAppViewContainer"] button[data-testid^="stBaseButton"]' in light_css

        inject_theme_css(dark_mode=True)
        dark_css = mock_md.call_args[0][0]
        assert "#0B1120" in dark_css
        assert "#111827" in dark_css


def test_dashboard_helpers_and_chart_styling() -> None:
    """Verify KPI card HTML, ISO date parsing, and dark/light Altair chart config."""
    import altair as alt

    card_html = _kpi_card("Revenue Gap", "$96,437", "Billed minus paid", warn=True, accent="warn-accent")
    assert "zc-kpi-card warn-accent" in card_html
    assert "zc-kpi-delta warn" in card_html
    assert "$96,437" in card_html

    assert _parse_iso_date("2024-05-01").isoformat() == "2024-05-01"
    assert _parse_iso_date("not-a-date") is None
    assert _parse_iso_date(None) is None

    df = pd.DataFrame({"x": ["A", "B"], "y": [10, 20]})
    base_chart = alt.Chart(df).mark_bar().encode(x="x:N", y="y:Q")
    dark_spec = _style_altair_chart(base_chart, dark_mode=True).to_dict()
    light_spec = _style_altair_chart(base_chart, dark_mode=False).to_dict()
    assert dark_spec["config"]["axis"]["labelColor"] == "#CBD5E1"
    assert light_spec["config"]["axis"]["labelColor"] == "#475569"


def test_assistant_message_rendering() -> None:
    """Verify render_assistant_message separates Verified DB Numbers from AI Explanation."""
    from ui.components import render_assistant_message

    mock_df = pd.DataFrame([{"total_billed": 500000.0, "total_paid": 350000.0}])
    resp = ChatbotResponse(
        success=True,
        question="Total billed vs paid?",
        generated_sql="SELECT 1",
        validated_sql="SELECT 1",
        answer="**Verified Database Numbers:**\n- total_billed: 500,000.00\n\nTotal billed is $500,000.",
        df=mock_df,
        row_count=1,
        execution_time_ms=4.2,
    )

    with (
        patch("ui.components.st.markdown") as mock_md,
        patch("ui.components.st.caption") as mock_cap,
        patch("ui.components.st.expander", return_value=MagicMock()),
        patch("ui.components.st.code"),
        patch("ui.components.st.dataframe") as mock_df_call,
        patch("ui.components.st.download_button") as mock_dl,
    ):
        render_assistant_message({"role": "assistant", "response": resp}, msg_index=0)
        rendered = " ".join(str(call.args[0]) for call in mock_md.call_args_list)
        assert "Verified Database Results" in rendered
        assert "AI Explanation" in rendered
        mock_cap.assert_called_once()
        mock_df_call.assert_called_once()
        mock_dl.assert_called_once()

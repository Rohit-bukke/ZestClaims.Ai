"""Automated frontend HUD & filterable metrics tests for ZestClaims AI."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from services.chatbot_service import ChatbotResponse
from services.metrics_service import (
    get_ar_status_breakdown,
    get_denial_reason_breakdown,
    get_filter_options,
    get_insurance_breakdown,
    get_rcm_summary_metrics,
    get_recent_claims,
    get_weekly_trends,
)
from ui.dashboard import (
    _kpi_hud_card,
    _parse_iso_date,
    _style_altair_chart,
    _svg_sparkline,
    _svg_zone_ring,
)
from ui.styles import get_theme_palette, inject_theme_css


def test_filterable_metrics_service() -> None:
    """Verify filter options, filtered KPIs, weekly trends, denial reasons, and claim search."""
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

    weekly_df = get_weekly_trends()
    assert not weekly_df.empty
    assert {"period", "period_start", "claim_count", "paid_count", "denied_count", "total_billed", "total_paid"}.issubset(
        weekly_df.columns
    )

    ins_df = get_insurance_breakdown()
    assert not ins_df.empty
    assert "collection_rate_pct" in ins_df.columns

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


def test_theme_css_emerald_hud_light_and_dark_modes() -> None:
    """Verify emerald HUD palettes and CSS rules in both Light and Dark modes."""
    light_p = get_theme_palette(dark_mode=False)
    dark_p = get_theme_palette(dark_mode=True)
    assert light_p["bg_main"] == "#F1F9F6"
    assert light_p["accent"] == "#059669"
    assert dark_p["bg_main"] == "#061210"
    assert dark_p["accent"] == "#10F2B4"

    with patch("ui.styles.st.html") as mock_html:
        inject_theme_css(dark_mode=False)
        light_css = mock_html.call_args[0][0]
        assert "#F1F9F6" in light_css
        assert "#E4F3ED" in light_css
        assert '[data-testid="stSidebar"] [data-testid="stAlertContainer"]' in light_css

        inject_theme_css(dark_mode=True)
        dark_css = mock_html.call_args[0][0]
        assert "#061210" in dark_css
        assert "#10F2B4" in dark_css
        assert "#stFloatingOverlayPortal" in dark_css
        assert "#vg-tooltip-element.vg-tooltip" in dark_css
        assert "st-key-zc_fab_wrap" in dark_css
        assert "st-key-zc_ai_drawer" in dark_css


def test_hud_svg_widgets_and_chart_styling() -> None:
    """Verify sparkline SVGs, zone rings, radar chart, HUD KPI cards, and Altair styling."""
    import altair as alt

    dark_p = get_theme_palette(dark_mode=True)
    light_p = get_theme_palette(dark_mode=False)

    for kind in ("area", "bars", "line", "filled"):
        svg = _svg_sparkline([10, 20, 15, 28], color=dark_p["accent"], kind=kind, uid=kind)
        assert "<svg" in svg and "</svg>" in svg

    ring = _svg_zone_ring(67.5, dark_p["accent"], dark_p["track_bg"])
    assert "stroke-dasharray" in ring

    ar_df = get_ar_status_breakdown()
    assert not ar_df.empty
    assert {"ar_status", "claim_count", "follow_up_count", "unpaid_exposure"}.issubset(ar_df.columns)

    card_html = _kpi_hud_card(
        "Denied Claims", "331", "Denial Rate 33.10%", [5, 7, 4], dark_p["warn"], "line", "test", warn=True
    )
    assert "zc-hud-kpi" in card_html
    assert "zc-kpi-delta warn" in card_html
    assert "331" in card_html

    assert _parse_iso_date("2024-05-01").isoformat() == "2024-05-01"
    assert _parse_iso_date("not-a-date") is None
    assert _parse_iso_date(None) is None

    df = pd.DataFrame({"x": ["A", "B"], "y": [10, 20]})
    base_chart = alt.Chart(df).mark_bar().encode(x="x:N", y="y:Q")
    dark_spec = _style_altair_chart(base_chart, dark_mode=True).to_dict()
    light_spec = _style_altair_chart(base_chart, dark_mode=False).to_dict()
    assert dark_spec["config"]["axis"]["labelColor"] == dark_p["text_muted"]
    assert light_spec["config"]["axis"]["labelColor"] == light_p["text_muted"]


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

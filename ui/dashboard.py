"""SciFi Emerald HUD Executive RCM Overview Dashboard for ZestClaims AI."""

import math
from datetime import date
from typing import Optional, Sequence

import altair as alt
import pandas as pd
import streamlit as st

from services.metrics_service import (
    get_ar_status_breakdown,
    get_claim_status_breakdown,
    get_denial_reason_breakdown,
    get_filter_options,
    get_insurance_breakdown,
    get_paid_claims_count,
    get_rcm_summary_metrics,
    get_recent_claims,
    get_weekly_trends,
)
from ui.styles import get_theme_palette


def _parse_iso_date(raw: Optional[str]) -> Optional[date]:
    if not raw:
        return None
    try:
        return date.fromisoformat(str(raw))
    except ValueError:
        return None


def _svg_sparkline(
    values: Sequence[float],
    color: str,
    kind: str = "area",
    uid: str = "sp1",
) -> str:
    """Build a compact inline SVG sparkline or mini-bar chart with zero blank lines."""
    pts_data = [float(v) for v in values] if len(values) > 0 else [0.0, 0.0]
    if len(pts_data) == 1:
        pts_data = [pts_data[0], pts_data[0]]

    w, h = 240, 50
    pad_y = 4
    v_min = min(pts_data)
    v_max = max(pts_data)
    span = (v_max - v_min) if v_max > v_min else 1.0

    if kind == "bars":
        n = len(pts_data)
        bar_w = max(3.0, (w / max(n, 1)) * 0.62)
        step = w / max(n, 1)
        bars = []
        for i, val in enumerate(pts_data):
            norm = (val - v_min) / span if v_max > v_min else 0.5
            bh = max(4.0, norm * (h - 8))
            x = i * step + (step - bar_w) / 2
            y = h - bh
            opacity = 0.45 + 0.55 * norm
            bars.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" '
                f'rx="1.5" fill="{color}" fill-opacity="{opacity:.2f}"/>'
            )
        return (
            f'<svg viewBox="0 0 {w} {h}" width="100%" height="50" preserveAspectRatio="none">'
            f"{''.join(bars)}</svg>"
        )

    coords = []
    n = len(pts_data)
    for i, val in enumerate(pts_data):
        x = (i / (n - 1)) * w
        norm = (val - v_min) / span if v_max > v_min else 0.5
        y = (h - pad_y) - norm * (h - 2 * pad_y)
        coords.append((x, y))

    line_d = " ".join(
        f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(coords)
    )
    if kind == "line":
        return (
            f'<svg viewBox="0 0 {w} {h}" width="100%" height="50" preserveAspectRatio="none">'
            f'<path d="{line_d}" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>'
            f"</svg>"
        )

    fill_opacity = "0.85" if kind == "filled" else "0.28"
    area_d = f"M0,{h} " + " ".join(f"L{x:.1f},{y:.1f}" for x, y in coords) + f" L{w},{h} Z"
    grad_id = f"grad_{uid}"
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" height="50" preserveAspectRatio="none">'
        f'<defs><linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{color}" stop-opacity="{fill_opacity}"/>'
        f'<stop offset="100%" stop-color="{color}" stop-opacity="0.03"/>'
        f"</linearGradient></defs>"
        f'<path d="{area_d}" fill="url(#{grad_id})"/>'
        f'<path d="{line_d}" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>'
        f"</svg>"
    )


def _kpi_hud_card(
    label: str,
    value: str,
    delta: str,
    spark_values: Sequence[float],
    color: str,
    kind: str,
    uid: str,
    warn: bool = False,
) -> str:
    delta_cls = "zc-kpi-delta warn" if warn else "zc-kpi-delta"
    spark_svg = _svg_sparkline(spark_values, color=color, kind=kind, uid=uid)
    return (
        f'<div class="zc-hud-kpi">'
        f'<div class="zc-hud-kpi-head"><span class="zc-kpi-label">{label}</span>'
        f'<span class="zc-kpi-icon">↗</span></div>'
        f'<div class="zc-hud-kpi-metric"><span class="zc-kpi-value">{value}</span>'
        f'<span class="{delta_cls}">{delta}</span></div>'
        f'<div class="zc-spark-wrap">{spark_svg}</div>'
        f"</div>"
    )


def _svg_zone_ring(pct: float, color: str, track_color: str) -> str:
    """Render a compact circular progress ring matching the reference Safe/Danger zone gauge."""
    clamped = max(0.0, min(100.0, float(pct)))
    r = 16
    c = 2 * math.pi * r
    dash = (clamped / 100.0) * c
    return (
        f'<svg width="42" height="42" viewBox="0 0 42 42">'
        f'<circle cx="21" cy="21" r="{r}" fill="none" stroke="{track_color}" stroke-width="4.5"/>'
        f'<circle cx="21" cy="21" r="{r}" fill="none" stroke="{color}" stroke-width="4.5" '
        f'stroke-dasharray="{dash:.1f} {c:.1f}" stroke-linecap="round" transform="rotate(-90 21 21)"/>'
        f"</svg>"
    )


def _style_altair_chart(chart: alt.Chart, dark_mode: bool) -> alt.Chart:
    """Apply emerald HUD light/dark axis, grid, and legend styling to an Altair chart."""
    p = get_theme_palette(dark_mode=dark_mode)
    return (
        chart.configure(background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=p["text_muted"],
            titleColor=p["text_muted"],
            gridColor=p["grid_line"],
            domainColor=p["grid_line"],
        )
        .configure_legend(
            labelColor=p["text_primary"],
            titleColor=p["text_muted"],
        )
    )


def _render_table(
    df: pd.DataFrame,
    dark_mode: bool,
    rename_map: dict[str, str],
    currency_cols: set[str],
    pct_cols: set[str],
    column_config: dict,
) -> None:
    """Render dark-mode-native .zc-table HTML or Light-mode formatted st.dataframe."""
    if dark_mode:
        display_df = df.copy()
        for col in currency_cols:
            if col in display_df.columns:
                display_df[col] = display_df[col].map(lambda v: f"${v:,.2f}" if v is not None else "")
        for col in pct_cols:
            if col in display_df.columns:
                display_df[col] = display_df[col].map(lambda v: f"{v:.2f}%" if v is not None else "")
        display_df = display_df.rename(columns=rename_map)
        html_table = display_df.to_html(index=False, classes="zc-table", border=0)
        st.markdown(f'<div class="zc-table-wrap">{html_table}</div>', unsafe_allow_html=True)
    else:
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config=column_config,
        )


def render_dashboard() -> None:
    """Render the SciFi Emerald HUD Healthcare RCM Executive Dashboard."""
    dark_mode = bool(st.session_state.get("dark_mode", False))
    palette = get_theme_palette(dark_mode=dark_mode)
    filter_opts = get_filter_options()

    # 0. Interactive Filter Bar
    min_date = _parse_iso_date(filter_opts.get("min_date"))
    max_date = _parse_iso_date(filter_opts.get("max_date"))

    f_col1, f_col2, f_col3 = st.columns([2, 2, 2])
    with f_col1:
        selected_insurance = st.multiselect(
            "Insurance Type",
            options=filter_opts.get("insurance_types", []),
            default=[],
            placeholder="All payers",
            key="dash_insurance",
        )
    with f_col2:
        selected_status = st.multiselect(
            "Claim Status",
            options=filter_opts.get("claim_statuses", []),
            default=[],
            placeholder="All statuses",
            key="dash_status",
        )
    with f_col3:
        start_str: Optional[str] = None
        end_str: Optional[str] = None
        if min_date and max_date:
            date_val = st.date_input(
                "Service Date Range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="dash_date_range",
            )
            if isinstance(date_val, tuple) and len(date_val) == 2:
                start_str = date_val[0].isoformat()
                end_str = date_val[1].isoformat()

    metrics = get_rcm_summary_metrics(
        insurance_types=selected_insurance or None,
        claim_statuses=selected_status or None,
        start_date=start_str,
        end_date=end_str,
    )
    if metrics is None:
        st.warning("Unable to load RCM metrics. Verify your database connection.")
        return

    paid_claims = get_paid_claims_count(
        insurance_types=selected_insurance or None,
        claim_statuses=selected_status or None,
        start_date=start_str,
        end_date=end_str,
    )
    weekly_df = get_weekly_trends(
        insurance_types=selected_insurance or None,
        claim_statuses=selected_status or None,
        start_date=start_str,
        end_date=end_str,
    )
    ins_df = get_insurance_breakdown(
        insurance_types=selected_insurance or None,
        claim_statuses=selected_status or None,
        start_date=start_str,
        end_date=end_str,
    )

    claim_series = weekly_df["claim_count"].tolist() if not weekly_df.empty else [metrics.total_claims]
    paid_series = weekly_df["paid_count"].tolist() if not weekly_df.empty else [paid_claims]
    denied_series = weekly_df["denied_count"].tolist() if not weekly_df.empty else [metrics.denied_claims]
    billed_series = weekly_df["total_billed"].tolist() if not weekly_df.empty else [metrics.total_billed]

    # 1. Row 1: 4 HUD Sparkline KPI Cards (matching reference top row)
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            _kpi_hud_card(
                label="Total Claims",
                value=f"{metrics.total_claims:,}",
                delta=f"+{metrics.collection_rate_pct:.1f}% collected",
                spark_values=claim_series,
                color=palette["accent"],
                kind="area",
                uid="claims",
            ),
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            _kpi_hud_card(
                label="Paid Claims",
                value=f"{paid_claims:,}",
                delta=f"${metrics.total_paid:,.0f} paid",
                spark_values=paid_series,
                color=palette["accent"],
                kind="bars",
                uid="paid",
            ),
            unsafe_allow_html=True,
        )
    with k3:
        is_high_denial = metrics.denial_rate_pct > 15
        st.markdown(
            _kpi_hud_card(
                label="Denied Claims",
                value=f"{metrics.denied_claims:,}",
                delta=f"{metrics.denial_rate_pct:.2f}% denial rate",
                spark_values=denied_series,
                color=palette["warn"] if is_high_denial else palette["accent_secondary"],
                kind="line",
                uid="denied",
                warn=is_high_denial,
            ),
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            _kpi_hud_card(
                label="Total Billed",
                value=f"${metrics.total_billed:,.0f}",
                delta=f"${metrics.revenue_gap:,.0f} gap",
                spark_values=billed_series,
                color=palette["accent"],
                kind="filled",
                uid="billed",
                warn=metrics.revenue_gap > 0,
            ),
            unsafe_allow_html=True,
        )

    # 2. Row 2: 3-Column Telemetry Row
    col_curve, col_skills, col_ar = st.columns([5, 3, 3])

    with col_curve:
        with st.container(border=False, height=405, key="hud_curve"):
            st.markdown(
                '<div class="zc-panel-head"><span class="zc-section-title">Revenue &amp; Collection Telemetry</span>'
                '<span class="zc-panel-pill">WEEKLY</span></div>',
                unsafe_allow_html=True,
            )
            collected_pct = metrics.collection_rate_pct
            gap_pct = max(0.0, 100.0 - collected_pct)
            ring_paid = _svg_zone_ring(collected_pct, palette["accent"], palette["track_bg"])
            ring_gap = _svg_zone_ring(gap_pct, palette["warn"], palette["track_bg"])
            st.markdown(
                f'<div class="zc-zone-row">'
                f'<div class="zc-zone-item">{ring_paid}<div>'
                f'<div class="zc-zone-title">Total Paid (Collected)</div>'
                f'<div class="zc-zone-val">${metrics.total_paid:,.0f}</div>'
                f'<div class="zc-zone-bar"><div style="width:{min(100, collected_pct):.1f}%;height:100%;background:{palette["accent"]};"></div></div>'
                f"</div></div>"
                f'<div class="zc-zone-item">{ring_gap}<div>'
                f'<div class="zc-zone-title">Revenue Gap (At Risk)</div>'
                f'<div class="zc-zone-val">${metrics.revenue_gap:,.0f}</div>'
                f'<div class="zc-zone-bar"><div style="width:{min(100, gap_pct):.1f}%;height:100%;background:{palette["warn"]};"></div></div>'
                f"</div></div>"
                f"</div>",
                unsafe_allow_html=True,
            )

            if not weekly_df.empty:
                melted = weekly_df.melt(
                    id_vars=["period_start"],
                    value_vars=["total_billed", "total_paid"],
                    var_name="Metric",
                    value_name="Amount ($)",
                )
                melted["Metric"] = melted["Metric"].replace(
                    {"total_billed": "Billed", "total_paid": "Paid"}
                )
                curve = (
                    alt.Chart(melted)
                    .mark_area(opacity=0.22, line={"size": 2.2})
                    .encode(
                        x=alt.X("period_start:T", title="Service Week"),
                        y=alt.Y("Amount ($):Q", title="USD ($)"),
                        color=alt.Color(
                            "Metric:N",
                            legend=alt.Legend(symbolOpacity=1.0, symbolStrokeWidth=2),
                            scale=alt.Scale(
                                domain=["Billed", "Paid"],
                                range=[palette["accent_secondary"], palette["accent"]],
                            ),
                        ),
                        tooltip=[
                            alt.Tooltip("period_start:T", title="Week"),
                            "Metric",
                            alt.Tooltip("Amount ($):Q", format="$,.2f"),
                        ],
                    )
                    .properties(height=205)
                )
                st.altair_chart(_style_altair_chart(curve, dark_mode), use_container_width=True)
            else:
                st.info("No weekly revenue data matches the active filters.")

    with col_skills:
        with st.container(border=False, height=405, key="hud_skills"):
            payer_cnt = len(ins_df)
            payer_label = "PAYER" if payer_cnt == 1 else "PAYERS"
            st.markdown(
                f'<div class="zc-panel-head"><span class="zc-section-title">Payer Collection Rates</span>'
                f'<span class="zc-panel-pill">{payer_cnt} {payer_label}</span></div>',
                unsafe_allow_html=True,
            )
            if not ins_df.empty:
                skill_rows = []
                for _, r in ins_df.iterrows():
                    pct = float(r.get("collection_rate_pct", 0.0))
                    clamped = max(4.0, min(100.0, pct))
                    skill_rows.append(
                        f'<div class="zc-skill-row">'
                        f'<div class="zc-skill-meta">'
                        f'<span><span class="zc-skill-name">{r["insurance_type"]}</span>'
                        f'<span class="zc-skill-sub">({int(r["claim_count"])} claims)</span></span>'
                        f'<span class="zc-skill-pct">{pct:.1f}%</span>'
                        f"</div>"
                        f'<div class="zc-skill-track">'
                        f'<div class="zc-skill-fill" style="width:{clamped:.1f}%;"><span class="zc-skill-knob"></span></div>'
                        f"</div>"
                        f"</div>"
                    )
                st.markdown("".join(skill_rows), unsafe_allow_html=True)
                st.caption("Share of billed revenue successfully collected per payer.")
            else:
                st.info("No payer performance data available.")

    with col_ar:
        with st.container(border=False, height=405, key="hud_ar"):
            ar_df = get_ar_status_breakdown(
                insurance_types=selected_insurance or None,
                claim_statuses=selected_status or None,
                start_date=start_str,
                end_date=end_str,
            )
            total_followups = int(ar_df["follow_up_count"].sum()) if not ar_df.empty else 0
            st.markdown(
                f'<div class="zc-panel-head"><span class="zc-section-title">AR &amp; Follow-Up Queue</span>'
                f'<span class="zc-panel-pill">{total_followups:,} FOLLOW-UPS</span></div>',
                unsafe_allow_html=True,
            )
            if not ar_df.empty:
                max_exposure = max(float(ar_df["unpaid_exposure"].max()), 1.0)
                ar_rows = []
                for _, r in ar_df.iterrows():
                    exposure = float(r["unpaid_exposure"])
                    share_pct = max(4.0, min(100.0, (exposure / max_exposure) * 100.0))
                    is_open = str(r["ar_status"]).lower() != "closed"
                    bar_bg = (
                        f"linear-gradient(90deg, {palette['warn']}, {palette['warn']})"
                        if is_open
                        else f"linear-gradient(90deg, {palette['accent_secondary']}, {palette['accent']})"
                    )
                    knob_border = palette["warn"] if is_open else palette["accent"]
                    ar_rows.append(
                        f'<div class="zc-skill-row">'
                        f'<div class="zc-skill-meta">'
                        f'<span><span class="zc-skill-name">{r["ar_status"]}</span>'
                        f'<span class="zc-skill-sub">({int(r["claim_count"])} claims • {int(r["follow_up_count"])} follow-ups)</span></span>'
                        f'<span class="zc-skill-pct">${exposure:,.0f}</span>'
                        f"</div>"
                        f'<div class="zc-skill-track">'
                        f'<div class="zc-skill-fill" style="width:{share_pct:.1f}%;background:{bar_bg};">'
                        f'<span class="zc-skill-knob" style="border-color:{knob_border};"></span></div>'
                        f"</div>"
                        f"</div>"
                    )
                st.markdown("".join(ar_rows), unsafe_allow_html=True)
                st.caption("Unpaid revenue gap & follow-up backlog grouped by AR status.")
            else:
                st.info("No AR queue telemetry for active filters.")

    # 3. Row 3: Denial Reason Codes & Insurance Performance Table + Status
    col_denial, col_ins = st.columns([2, 3])

    with col_denial:
        with st.container(border=False, key="hud_denial"):
            st.markdown(
                '<div class="zc-panel-head"><span class="zc-section-title">Top Denial Reason Codes</span>'
                '<span class="zc-panel-pill">EXPOSURE</span></div>',
                unsafe_allow_html=True,
            )
            denial_df = get_denial_reason_breakdown(
                limit=8,
                insurance_types=selected_insurance or None,
                claim_statuses=selected_status or None,
                start_date=start_str,
                end_date=end_str,
            )
            if not denial_df.empty:
                denial_chart = (
                    alt.Chart(denial_df)
                    .mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5, color=palette["warn"])
                    .encode(
                        y=alt.Y(
                            "reason_code:N",
                            sort="-x",
                            title=None,
                            axis=alt.Axis(labelOverlap=False, labelLimit=240),
                        ),
                        x=alt.X("denied_count:Q", title="Denied Claims"),
                        tooltip=[
                            "reason_code",
                            "denied_count",
                            alt.Tooltip("denied_billed:Q", title="Billed Exposure", format="$,.2f"),
                        ],
                    )
                    .properties(height=250)
                )
                st.altair_chart(_style_altair_chart(denial_chart, dark_mode), use_container_width=True)
            else:
                st.info("No denied claims in the selected cohort.")

    with col_ins:
        with st.container(border=False, key="hud_ins"):
            st.markdown(
                '<div class="zc-panel-head"><span class="zc-section-title">Insurance-Wise Performance &amp; Status</span>'
                '<span class="zc-panel-pill">PAYER LEDGER</span></div>',
                unsafe_allow_html=True,
            )
            if not ins_df.empty:
                _render_table(
                    ins_df,
                    dark_mode=dark_mode,
                    rename_map={
                        "insurance_type": "Payer",
                        "claim_count": "Claims",
                        "total_billed": "Total Billed",
                        "total_paid": "Total Paid",
                        "collection_rate_pct": "Collection Rate",
                        "denial_rate_pct": "Denial Rate",
                    },
                    currency_cols={"total_billed", "total_paid"},
                    pct_cols={"collection_rate_pct", "denial_rate_pct"},
                    column_config={
                        "insurance_type": st.column_config.TextColumn("Payer"),
                        "claim_count": st.column_config.NumberColumn("Claims", format="%d"),
                        "total_billed": st.column_config.NumberColumn("Total Billed", format="$%,.2f"),
                        "total_paid": st.column_config.NumberColumn("Total Paid", format="$%,.2f"),
                        "collection_rate_pct": st.column_config.NumberColumn("Collection Rate", format="%.2f%%"),
                        "denial_rate_pct": st.column_config.NumberColumn("Denial Rate", format="%.2f%%"),
                    },
                )
            else:
                st.info("No insurance breakdown data matches the active filters.")

            status_df = get_claim_status_breakdown(
                insurance_types=selected_insurance or None,
                claim_statuses=selected_status or None,
                start_date=start_str,
                end_date=end_str,
            )
            if not status_df.empty:
                status_bar = (
                    alt.Chart(status_df)
                    .mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5)
                    .encode(
                        y=alt.Y(
                            "claim_status:N",
                            sort="-x",
                            title=None,
                            axis=alt.Axis(labelOverlap=False, labelLimit=180),
                        ),
                        x=alt.X("claim_count:Q", title="Claims"),
                        color=alt.Color(
                            "claim_status:N",
                            legend=None,
                            scale=alt.Scale(
                                domain=["Paid", "Under Review", "Denied"],
                                range=[palette["accent"], palette["accent_secondary"], palette["warn"]],
                            ),
                        ),
                        tooltip=["claim_status", "claim_count"],
                    )
                    .properties(height=135)
                )
                st.altair_chart(_style_altair_chart(status_bar, dark_mode), use_container_width=True)

    # 4. Row 4: Searchable Recent Claims Activity
    with st.container(border=False, key="hud_audit"):
        st.markdown(
            '<div class="zc-panel-head"><span class="zc-section-title">Recent Claims Activity</span>'
            '<span class="zc-panel-pill">AUDIT LOG</span></div>',
            unsafe_allow_html=True,
        )
        s_col, l_col = st.columns([4, 1])
        with s_col:
            search_query = st.text_input(
                "Search Claims",
                placeholder="Filter by Claim ID, Provider ID, Procedure Code, or Diagnosis Code...",
                label_visibility="collapsed",
                key="dash_search",
            )
        with l_col:
            row_limit = st.selectbox(
                "Rows",
                options=[15, 30, 50],
                index=0,
                label_visibility="collapsed",
                key="dash_limit",
            )

        recent_df = get_recent_claims(
            limit=row_limit,
            insurance_types=selected_insurance or None,
            claim_statuses=selected_status or None,
            start_date=start_str,
            end_date=end_str,
            search_query=search_query or None,
        )
        if not recent_df.empty:
            _render_table(
                recent_df,
                dark_mode=dark_mode,
                rename_map={
                    "claim_id": "Claim ID",
                    "date_of_service": "Service Date",
                    "insurance_type": "Payer",
                    "procedure_code": "CPT",
                    "diagnosis_code": "ICD",
                    "billed_amount": "Billed",
                    "paid_amount": "Paid",
                    "claim_status": "Status",
                    "outcome": "Outcome",
                },
                currency_cols={"billed_amount", "paid_amount"},
                pct_cols=set(),
                column_config={
                    "claim_id": st.column_config.TextColumn("Claim ID"),
                    "date_of_service": st.column_config.TextColumn("Service Date"),
                    "insurance_type": st.column_config.TextColumn("Payer"),
                    "procedure_code": st.column_config.TextColumn("CPT"),
                    "diagnosis_code": st.column_config.TextColumn("ICD"),
                    "billed_amount": st.column_config.NumberColumn("Billed", format="$%,.2f"),
                    "paid_amount": st.column_config.NumberColumn("Paid", format="$%,.2f"),
                    "claim_status": st.column_config.TextColumn("Status"),
                    "outcome": st.column_config.TextColumn("Outcome"),
                },
            )
            csv_bytes = recent_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Export Filtered Claims (CSV)",
                data=csv_bytes,
                file_name="zestclaims_filtered_claims.csv",
                mime="text/csv",
                key="dash_export_csv",
            )
        else:
            st.info("No recent claims match your current filters or search query.")

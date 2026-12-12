"""Executive RCM Overview Dashboard view for ZestClaims AI."""

from datetime import date
from typing import Optional

import altair as alt
import streamlit as st

from services.metrics_service import (
    get_claim_status_breakdown,
    get_denial_reason_breakdown,
    get_filter_options,
    get_insurance_breakdown,
    get_monthly_trends,
    get_paid_claims_count,
    get_rcm_summary_metrics,
    get_recent_claims,
)


def _kpi_card(
    label: str,
    value: str,
    delta: str,
    warn: bool = False,
    accent: str = "",
) -> str:
    delta_cls = "zc-kpi-delta warn" if warn else "zc-kpi-delta"
    card_cls = f"zc-kpi-card {accent}".strip()
    return (
        f'<div class="{card_cls}">'
        f'<div class="zc-kpi-label">{label}</div>'
        f'<div class="zc-kpi-value">{value}</div>'
        f'<div class="{delta_cls}">{delta}</div>'
        f"</div>"
    )


def _style_altair_chart(chart: alt.Chart, dark_mode: bool) -> alt.Chart:
    """Apply light/dark mode axis, grid, and legend styling to an Altair chart."""
    label_color = "#CBD5E1" if dark_mode else "#475569"
    grid_color = "#1E293B" if dark_mode else "#E2E8F0"
    return (
        chart.configure(background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=label_color,
            titleColor=label_color,
            gridColor=grid_color,
            domainColor=grid_color,
        )
        .configure_legend(
            labelColor=label_color,
            titleColor=label_color,
        )
    )


def _parse_iso_date(raw: Optional[str]) -> Optional[date]:
    if not raw:
        return None
    try:
        return date.fromisoformat(str(raw))
    except ValueError:
        return None


def _render_dark_table(df, rename_map: dict[str, str], currency_cols: set[str], pct_cols: set[str]) -> None:
    """Render a dark-mode-native HTML table so Glide Data Grid canvas doesn't stay white."""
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


def render_dashboard() -> None:
    """Render the Executive Healthcare RCM Bento Dashboard."""
    dark_mode = bool(st.session_state.get("dark_mode", False))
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

    # 1. Executive KPI Bento Row
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.markdown(
            _kpi_card("Total Claims", f"{metrics.total_claims:,}", "Filtered cohort" if (selected_insurance or selected_status) else "100% synthetic dataset"),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            _kpi_card(
                "Paid Claims",
                f"{paid_claims:,}",
                f"{metrics.collection_rate_pct:.1f}% collection rate",
                accent="teal-accent",
            ),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            _kpi_card(
                "Denied Claims",
                f"{metrics.denied_claims:,}",
                "Requires AR follow-up",
                warn=metrics.denied_claims > 0,
                accent="warn-accent" if metrics.denied_claims > 0 else "",
            ),
            unsafe_allow_html=True,
        )
    with c4:
        is_high_denial = metrics.denial_rate_pct > 15
        st.markdown(
            _kpi_card(
                "Denial Rate",
                f"{metrics.denial_rate_pct:.2f}%",
                "Target < 15.0%",
                warn=is_high_denial,
                accent="warn-accent" if is_high_denial else "teal-accent",
            ),
            unsafe_allow_html=True,
        )
    with c5:
        st.markdown(
            _kpi_card(
                "Total Paid",
                f"${metrics.total_paid:,.0f}",
                f"${metrics.total_billed:,.0f} billed",
                accent="teal-accent",
            ),
            unsafe_allow_html=True,
        )
    with c6:
        st.markdown(
            _kpi_card(
                "Revenue Gap",
                f"${metrics.revenue_gap:,.0f}",
                "Billed minus paid",
                warn=metrics.revenue_gap > 0,
                accent="warn-accent",
            ),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 1.25rem'></div>", unsafe_allow_html=True)

    # 2. Primary Analytical Charts Row
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown('<div class="zc-section-title">Monthly Revenue & Claim Volume</div>', unsafe_allow_html=True)
        trends_df = get_monthly_trends(
            insurance_types=selected_insurance or None,
            claim_statuses=selected_status or None,
            start_date=start_str,
            end_date=end_str,
        )
        if not trends_df.empty:
            melted = trends_df.melt(
                id_vars=["month"],
                value_vars=["total_billed", "total_paid"],
                var_name="Metric",
                value_name="Amount ($)",
            )
            melted["Metric"] = melted["Metric"].replace(
                {"total_billed": "Billed", "total_paid": "Paid"}
            )
            chart = (
                alt.Chart(melted)
                .mark_area(opacity=0.25, line={"size": 2.5})
                .encode(
                    x=alt.X("month:N", title="Service Month"),
                    y=alt.Y("Amount ($):Q", title="USD ($)"),
                    color=alt.Color(
                        "Metric:N",
                        scale=alt.Scale(domain=["Billed", "Paid"], range=["#2563EB", "#0D9488"]),
                    ),
                    tooltip=["month", "Metric", alt.Tooltip("Amount ($):Q", format="$,.2f")],
                )
                .properties(height=280)
            )
            st.altair_chart(_style_altair_chart(chart, dark_mode), use_container_width=True)
        else:
            st.info("No monthly trend data matches the active filters.")

    with col_right:
        st.markdown('<div class="zc-section-title">Claim Status Distribution</div>', unsafe_allow_html=True)
        status_df = get_claim_status_breakdown(
            insurance_types=selected_insurance or None,
            claim_statuses=selected_status or None,
            start_date=start_str,
            end_date=end_str,
        )
        if not status_df.empty:
            bar = (
                alt.Chart(status_df)
                .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6)
                .encode(
                    y=alt.Y("claim_status:N", sort="-x", title=None),
                    x=alt.X("claim_count:Q", title="Claims"),
                    color=alt.Color(
                        "claim_status:N",
                        legend=None,
                        scale=alt.Scale(range=["#2563EB", "#0D9488", "#64748B"]),
                    ),
                    tooltip=["claim_status", "claim_count"],
                )
                .properties(height=280)
            )
            st.altair_chart(_style_altair_chart(bar, dark_mode), use_container_width=True)
        else:
            st.info("No claim status data matches the active filters.")

    # 3. Denial Reason Codes & Insurance Performance
    col_denial, col_ins = st.columns([2, 3])

    with col_denial:
        st.markdown('<div class="zc-section-title">Top Denial Reason Codes</div>', unsafe_allow_html=True)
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
                .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6, color="#DC2626")
                .encode(
                    y=alt.Y("reason_code:N", sort="-x", title=None),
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
        st.markdown('<div class="zc-section-title">Insurance-Wise Performance</div>', unsafe_allow_html=True)
        ins_df = get_insurance_breakdown(
            insurance_types=selected_insurance or None,
            claim_statuses=selected_status or None,
            start_date=start_str,
            end_date=end_str,
        )
        if not ins_df.empty:
            if dark_mode:
                _render_dark_table(
                    ins_df,
                    rename_map={
                        "insurance_type": "Payer",
                        "claim_count": "Claims",
                        "total_billed": "Total Billed",
                        "total_paid": "Total Paid",
                        "denial_rate_pct": "Denial Rate",
                    },
                    currency_cols={"total_billed", "total_paid"},
                    pct_cols={"denial_rate_pct"},
                )
            else:
                st.dataframe(
                    ins_df,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "insurance_type": st.column_config.TextColumn("Payer"),
                        "claim_count": st.column_config.NumberColumn("Claims", format="%d"),
                        "total_billed": st.column_config.NumberColumn("Total Billed", format="$%,.2f"),
                        "total_paid": st.column_config.NumberColumn("Total Paid", format="$%,.2f"),
                        "denial_rate_pct": st.column_config.NumberColumn("Denial Rate", format="%.2f%%"),
                    },
                )
        else:
            st.info("No insurance breakdown data matches the active filters.")

    # 4. Searchable Recent Claims Activity
    st.markdown('<div class="zc-section-title" style="margin-top: 1rem;">Recent Claims Activity</div>', unsafe_allow_html=True)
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
        if dark_mode:
            _render_dark_table(
                recent_df,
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
            )
        else:
            st.dataframe(
                recent_df,
                use_container_width=True,
                hide_index=True,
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

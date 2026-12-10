"""Executive RCM Overview Dashboard view for ZestClaims AI."""

import altair as alt
import streamlit as st

from services.metrics_service import (
    get_claim_status_breakdown,
    get_insurance_breakdown,
    get_monthly_trends,
    get_paid_claims_count,
    get_rcm_summary_metrics,
    get_recent_claims,
)


def _kpi_card(label: str, value: str, delta: str, warn: bool = False) -> str:
    delta_cls = "zc-kpi-delta warn" if warn else "zc-kpi-delta"
    return (
        f'<div class="zc-kpi-card">'
        f'<div class="zc-kpi-label">{label}</div>'
        f'<div class="zc-kpi-value">{value}</div>'
        f'<div class="{delta_cls}">{delta}</div>'
        f"</div>"
    )


def render_dashboard() -> None:
    """Render the Executive Healthcare RCM Bento Dashboard."""
    metrics = get_rcm_summary_metrics()
    if metrics is None:
        st.warning("Unable to load RCM metrics. Verify your database connection.")
        return

    paid_claims = get_paid_claims_count()

    # 1. Executive KPI Bento Row
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(
            _kpi_card("Total Claims", f"{metrics.total_claims:,}", "100% synthetic dataset"),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            _kpi_card("Paid Claims", f"{paid_claims:,}", f"{metrics.collection_rate_pct:.1f}% collection rate"),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            _kpi_card("Denied Claims", f"{metrics.denied_claims:,}", "Requires AR follow-up", warn=True),
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            _kpi_card("Denial Rate", f"{metrics.denial_rate_pct:.2f}%", "Target < 15.0%", warn=metrics.denial_rate_pct > 15),
            unsafe_allow_html=True,
        )
    with c5:
        st.markdown(
            _kpi_card("Total Revenue", f"${metrics.total_paid:,.0f}", f"${metrics.total_billed:,.0f} billed"),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 1.25rem'></div>", unsafe_allow_html=True)

    # 2. Analytical Charts Row
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown('<div class="zc-section-title">Monthly Revenue & Claim Volume</div>', unsafe_allow_html=True)
        trends_df = get_monthly_trends()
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
            st.altair_chart(chart, use_container_width=True)
        else:
            st.info("No monthly trend data available.")

    with col_right:
        st.markdown('<div class="zc-section-title">Claim Status Distribution</div>', unsafe_allow_html=True)
        status_df = get_claim_status_breakdown()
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
            st.altair_chart(bar, use_container_width=True)
        else:
            st.info("No claim status data available.")

    # 3. Insurance Breakdown & Recent Claims
    st.markdown('<div class="zc-section-title">Insurance-Wise Performance</div>', unsafe_allow_html=True)
    ins_df = get_insurance_breakdown()
    if not ins_df.empty:
        st.dataframe(ins_df, use_container_width=True, hide_index=True)

    st.markdown('<div class="zc-section-title" style="margin-top: 1rem;">Recent Claims Activity</div>', unsafe_allow_html=True)
    recent_df = get_recent_claims(limit=15)
    if not recent_df.empty:
        st.dataframe(recent_df, use_container_width=True, hide_index=True)
    else:
        st.info("No recent claims found.")

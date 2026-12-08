"""Explicit Healthcare RCM metric definitions and summary queries."""

from dataclasses import dataclass
from typing import Optional

from services.query_service import execute_safe_query


@dataclass(frozen=True)
class RcmSummaryMetrics:
    """Top-level Revenue Cycle Management KPIs from synthetic_claims."""

    total_claims: int
    total_billed: float
    total_allowed: float
    total_paid: float
    denied_claims: int
    denial_rate_pct: float
    collection_rate_pct: float
    revenue_gap: float


def get_rcm_summary_metrics() -> Optional[RcmSummaryMetrics]:
    """Compute canonical RCM KPIs directly from synthetic_claims."""
    sql = """
    SELECT
        COUNT(*) AS total_claims,
        ROUND(COALESCE(SUM(billed_amount), 0), 2) AS total_billed,
        ROUND(COALESCE(SUM(allowed_amount), 0), 2) AS total_allowed,
        ROUND(COALESCE(SUM(paid_amount), 0), 2) AS total_paid,
        SUM(CASE WHEN outcome = 'Denied' THEN 1 ELSE 0 END) AS denied_claims,
        ROUND(
            100.0 * SUM(CASE WHEN outcome = 'Denied' THEN 1 ELSE 0 END)
            / NULLIF(COUNT(*), 0),
            2
        ) AS denial_rate_pct,
        ROUND(
            100.0 * COALESCE(SUM(paid_amount), 0)
            / NULLIF(COALESCE(SUM(billed_amount), 0), 0),
            2
        ) AS collection_rate_pct,
        ROUND(COALESCE(SUM(billed_amount - paid_amount), 0), 2) AS revenue_gap
    FROM synthetic_claims
    """
    res = execute_safe_query(sql)
    if not res.success or res.df is None or res.df.empty:
        return None

    row = res.df.iloc[0]
    return RcmSummaryMetrics(
        total_claims=int(row["total_claims"]),
        total_billed=float(row["total_billed"]),
        total_allowed=float(row["total_allowed"]),
        total_paid=float(row["total_paid"]),
        denied_claims=int(row["denied_claims"]),
        denial_rate_pct=float(row["denial_rate_pct"]),
        collection_rate_pct=float(row["collection_rate_pct"]),
        revenue_gap=float(row["revenue_gap"]),
    )

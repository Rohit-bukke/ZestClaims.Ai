"""Explicit Healthcare RCM metric definitions and summary queries."""

from dataclasses import dataclass
from typing import Any, Optional, Sequence

import pandas as pd

from config import config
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


def _build_sqlite_filters(
    insurance_types: Optional[Sequence[str]] = None,
    claim_statuses: Optional[Sequence[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    search_query: Optional[str] = None,
    extra_clauses: Optional[Sequence[str]] = None,
) -> tuple[str, dict[str, Any]]:
    """Build a parameterized WHERE clause for synthetic_claims queries."""
    clauses: list[str] = list(extra_clauses or [])
    params: dict[str, Any] = {}

    if insurance_types:
        placeholders = []
        for idx, ins in enumerate(insurance_types):
            key = f"ins_{idx}"
            placeholders.append(f":{key}")
            params[key] = ins
        clauses.append(f"insurance_type IN ({', '.join(placeholders)})")

    if claim_statuses:
        placeholders = []
        for idx, status in enumerate(claim_statuses):
            key = f"status_{idx}"
            placeholders.append(f":{key}")
            params[key] = status
        clauses.append(f"claim_status IN ({', '.join(placeholders)})")

    if start_date:
        clauses.append("date_of_service >= :start_date")
        params["start_date"] = start_date

    if end_date:
        clauses.append("date_of_service <= :end_date")
        params["end_date"] = end_date

    if search_query and search_query.strip():
        clauses.append(
            "(LOWER(claim_id) LIKE :search_q OR LOWER(provider_id) LIKE :search_q "
            "OR LOWER(procedure_code) LIKE :search_q OR LOWER(diagnosis_code) LIKE :search_q)"
        )
        params["search_q"] = f"%{search_query.strip().lower()}%"

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where_sql, params


def get_filter_options() -> dict[str, Any]:
    """Return distinct insurance types, claim statuses, and date bounds for dashboard filters."""
    defaults: dict[str, Any] = {
        "insurance_types": [],
        "claim_statuses": [],
        "min_date": None,
        "max_date": None,
    }
    if config.database.backend.lower() == "postgres":
        return defaults

    ins_res = execute_safe_query(
        "SELECT DISTINCT insurance_type FROM synthetic_claims ORDER BY insurance_type ASC"
    )
    status_res = execute_safe_query(
        "SELECT DISTINCT claim_status FROM synthetic_claims ORDER BY claim_status ASC"
    )
    date_res = execute_safe_query(
        "SELECT MIN(date_of_service) AS min_date, MAX(date_of_service) AS max_date FROM synthetic_claims"
    )

    if ins_res.success and ins_res.df is not None and not ins_res.df.empty:
        defaults["insurance_types"] = ins_res.df["insurance_type"].dropna().tolist()
    if status_res.success and status_res.df is not None and not status_res.df.empty:
        defaults["claim_statuses"] = status_res.df["claim_status"].dropna().tolist()
    if date_res.success and date_res.df is not None and not date_res.df.empty:
        defaults["min_date"] = date_res.df.iloc[0]["min_date"]
        defaults["max_date"] = date_res.df.iloc[0]["max_date"]
    return defaults


def get_rcm_summary_metrics(
    insurance_types: Optional[Sequence[str]] = None,
    claim_statuses: Optional[Sequence[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> Optional[RcmSummaryMetrics]:
    """Compute canonical RCM KPIs directly from the active database backend."""
    params: dict[str, Any] = {}
    if config.database.backend.lower() == "postgres":
        sql = """
        SELECT
            (SELECT COUNT(*) FROM claims) AS total_claims,
            (SELECT ROUND(COALESCE(SUM(claim_amount), 0), 2) FROM claims) AS total_billed,
            (SELECT ROUND(COALESCE(SUM(claim_amount), 0), 2) FROM claims) AS total_allowed,
            (SELECT ROUND(COALESCE(SUM(paid_amount), 0), 2) FROM payments) AS total_paid,
            (SELECT COUNT(DISTINCT claim_id) FROM denials) AS denied_claims,
            ROUND(
                100.0 * (SELECT COUNT(DISTINCT claim_id) FROM denials)
                / NULLIF((SELECT COUNT(*) FROM claims), 0),
                2
            ) AS denial_rate_pct,
            ROUND(
                100.0 * (SELECT COALESCE(SUM(paid_amount), 0) FROM payments)
                / NULLIF((SELECT COALESCE(SUM(claim_amount), 0) FROM claims), 0),
                2
            ) AS collection_rate_pct,
            ROUND(
                (SELECT COALESCE(SUM(claim_amount), 0) FROM claims)
                - (SELECT COALESCE(SUM(paid_amount), 0) FROM payments),
                2
            ) AS revenue_gap
        """
    else:
        where_sql, params = _build_sqlite_filters(
            insurance_types=insurance_types,
            claim_statuses=claim_statuses,
            start_date=start_date,
            end_date=end_date,
        )
        sql = f"""
        SELECT
            COUNT(*) AS total_claims,
            ROUND(COALESCE(SUM(billed_amount), 0), 2) AS total_billed,
            ROUND(COALESCE(SUM(allowed_amount), 0), 2) AS total_allowed,
            ROUND(COALESCE(SUM(paid_amount), 0), 2) AS total_paid,
            COALESCE(SUM(CASE WHEN outcome = 'Denied' THEN 1 ELSE 0 END), 0) AS denied_claims,
            COALESCE(ROUND(
                100.0 * SUM(CASE WHEN outcome = 'Denied' THEN 1 ELSE 0 END)
                / NULLIF(COUNT(*), 0),
                2
            ), 0) AS denial_rate_pct,
            COALESCE(ROUND(
                100.0 * COALESCE(SUM(paid_amount), 0)
                / NULLIF(COALESCE(SUM(billed_amount), 0), 0),
                2
            ), 0) AS collection_rate_pct,
            ROUND(COALESCE(SUM(billed_amount - paid_amount), 0), 2) AS revenue_gap
        FROM synthetic_claims
        {where_sql}
        """
    res = execute_safe_query(sql, params=params)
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


def get_paid_claims_count(
    insurance_types: Optional[Sequence[str]] = None,
    claim_statuses: Optional[Sequence[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> int:
    """Return the count of claims with Paid outcome."""
    if config.database.backend.lower() == "postgres":
        sql = "SELECT COUNT(*) AS cnt FROM claims WHERE claim_status = 'Paid'"
        params: dict[str, Any] = {}
    else:
        where_sql, params = _build_sqlite_filters(
            insurance_types=insurance_types,
            claim_statuses=claim_statuses,
            start_date=start_date,
            end_date=end_date,
            extra_clauses=["outcome = 'Paid'"],
        )
        sql = f"SELECT COUNT(*) AS cnt FROM synthetic_claims {where_sql}"
    res = execute_safe_query(sql, params=params)
    if res.success and res.df is not None and not res.df.empty:
        return int(res.df.iloc[0]["cnt"])
    return 0


def get_monthly_trends(
    insurance_types: Optional[Sequence[str]] = None,
    claim_statuses: Optional[Sequence[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> pd.DataFrame:
    """Return monthly claim volume, billed, and paid revenue trends."""
    where_sql, params = _build_sqlite_filters(
        insurance_types=insurance_types,
        claim_statuses=claim_statuses,
        start_date=start_date,
        end_date=end_date,
    )
    sql = f"""
    SELECT
        strftime('%Y-%m', date_of_service) AS month,
        COUNT(*) AS claim_count,
        SUM(CASE WHEN outcome = 'Paid' THEN 1 ELSE 0 END) AS paid_count,
        SUM(CASE WHEN outcome = 'Denied' THEN 1 ELSE 0 END) AS denied_count,
        ROUND(SUM(billed_amount), 2) AS total_billed,
        ROUND(SUM(paid_amount), 2) AS total_paid
    FROM synthetic_claims
    {where_sql}
    GROUP BY month
    ORDER BY month ASC
    """
    res = execute_safe_query(sql, params=params)
    return res.df if res.success and res.df is not None else pd.DataFrame()


def get_weekly_trends(
    insurance_types: Optional[Sequence[str]] = None,
    claim_statuses: Optional[Sequence[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> pd.DataFrame:
    """Return weekly telemetry trends for HUD sparklines and revenue curve."""
    where_sql, params = _build_sqlite_filters(
        insurance_types=insurance_types,
        claim_statuses=claim_statuses,
        start_date=start_date,
        end_date=end_date,
    )
    sql = f"""
    SELECT
        strftime('%Y-W%W', date_of_service) AS period,
        MIN(date_of_service) AS period_start,
        COUNT(*) AS claim_count,
        SUM(CASE WHEN outcome = 'Paid' THEN 1 ELSE 0 END) AS paid_count,
        SUM(CASE WHEN outcome = 'Denied' THEN 1 ELSE 0 END) AS denied_count,
        ROUND(SUM(billed_amount), 2) AS total_billed,
        ROUND(SUM(paid_amount), 2) AS total_paid
    FROM synthetic_claims
    {where_sql}
    GROUP BY period
    ORDER BY period ASC
    """
    res = execute_safe_query(sql, params=params)
    return res.df if res.success and res.df is not None else pd.DataFrame()


def get_insurance_breakdown(
    insurance_types: Optional[Sequence[str]] = None,
    claim_statuses: Optional[Sequence[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> pd.DataFrame:
    """Return claim volume, financials, collection rate, and denial rate by insurance type."""
    where_sql, params = _build_sqlite_filters(
        insurance_types=insurance_types,
        claim_statuses=claim_statuses,
        start_date=start_date,
        end_date=end_date,
    )
    sql = f"""
    SELECT
        insurance_type,
        COUNT(*) AS claim_count,
        ROUND(SUM(billed_amount), 2) AS total_billed,
        ROUND(SUM(paid_amount), 2) AS total_paid,
        ROUND(100.0 * COALESCE(SUM(paid_amount), 0) / NULLIF(SUM(billed_amount), 0), 2) AS collection_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN outcome = 'Denied' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS denial_rate_pct
    FROM synthetic_claims
    {where_sql}
    GROUP BY insurance_type
    ORDER BY total_billed DESC
    """
    res = execute_safe_query(sql, params=params)
    return res.df if res.success and res.df is not None else pd.DataFrame()


def get_claim_status_breakdown(
    insurance_types: Optional[Sequence[str]] = None,
    claim_statuses: Optional[Sequence[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> pd.DataFrame:
    """Return claim counts grouped by claim_status."""
    where_sql, params = _build_sqlite_filters(
        insurance_types=insurance_types,
        claim_statuses=claim_statuses,
        start_date=start_date,
        end_date=end_date,
    )
    sql = f"""
    SELECT claim_status, COUNT(*) AS claim_count
    FROM synthetic_claims
    {where_sql}
    GROUP BY claim_status
    ORDER BY claim_count DESC
    """
    res = execute_safe_query(sql, params=params)
    return res.df if res.success and res.df is not None else pd.DataFrame()


def get_ar_status_breakdown(
    insurance_types: Optional[Sequence[str]] = None,
    claim_statuses: Optional[Sequence[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> pd.DataFrame:
    """Return Accounts Receivable status breakdown with unpaid exposure and follow-up counts."""
    where_sql, params = _build_sqlite_filters(
        insurance_types=insurance_types,
        claim_statuses=claim_statuses,
        start_date=start_date,
        end_date=end_date,
    )
    sql = f"""
    SELECT
        ar_status,
        COUNT(*) AS claim_count,
        SUM(CASE WHEN LOWER(follow_up_required) = 'yes' THEN 1 ELSE 0 END) AS follow_up_count,
        ROUND(COALESCE(SUM(billed_amount - paid_amount), 0), 2) AS unpaid_exposure
    FROM synthetic_claims
    {where_sql}
    GROUP BY ar_status
    ORDER BY unpaid_exposure DESC
    """
    res = execute_safe_query(sql, params=params)
    return res.df if res.success and res.df is not None else pd.DataFrame()


def get_denial_reason_breakdown(
    limit: int = 8,
    insurance_types: Optional[Sequence[str]] = None,
    claim_statuses: Optional[Sequence[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> pd.DataFrame:
    """Return top denial reason codes by claim count and billed exposure."""
    where_sql, params = _build_sqlite_filters(
        insurance_types=insurance_types,
        claim_statuses=claim_statuses,
        start_date=start_date,
        end_date=end_date,
        extra_clauses=["outcome = 'Denied'"],
    )
    sql = f"""
    SELECT
        reason_code,
        COUNT(*) AS denied_count,
        ROUND(SUM(billed_amount), 2) AS denied_billed
    FROM synthetic_claims
    {where_sql}
    GROUP BY reason_code
    ORDER BY denied_count DESC
    LIMIT {int(limit)}
    """
    res = execute_safe_query(sql, params=params)
    return res.df if res.success and res.df is not None else pd.DataFrame()


def get_recent_claims(
    limit: int = 20,
    insurance_types: Optional[Sequence[str]] = None,
    claim_statuses: Optional[Sequence[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    search_query: Optional[str] = None,
) -> pd.DataFrame:
    """Return most recent claims activity."""
    where_sql, params = _build_sqlite_filters(
        insurance_types=insurance_types,
        claim_statuses=claim_statuses,
        start_date=start_date,
        end_date=end_date,
        search_query=search_query,
    )
    sql = f"""
    SELECT
        claim_id,
        date_of_service,
        insurance_type,
        procedure_code,
        diagnosis_code,
        billed_amount,
        paid_amount,
        claim_status,
        outcome
    FROM synthetic_claims
    {where_sql}
    ORDER BY date_of_service DESC
    LIMIT {int(limit)}
    """
    res = execute_safe_query(sql, params=params)
    return res.df if res.success and res.df is not None else pd.DataFrame()

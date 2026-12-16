"""FastAPI backend wrapper for ZestClaims AI (provides Swagger UI at /docs)."""

import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ai.llm_provider import check_llm_health, get_active_model_name, get_active_provider
from ai.sql_validator import validate_sql
from config import config
from database.connection import test_connection
from services.chatbot_service import ask_chatbot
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
from services.query_service import execute_safe_query

app = FastAPI(
    title="ZestClaims AI API",
    description="Local Healthcare RCM Analytics & Text-to-SQL Backend API",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class DashboardFilters:
    """Shared query parameter parser for filtered RCM dashboard endpoints."""

    def __init__(
        self,
        insurance_types: Optional[List[str]] = Query(default=None),
        claim_statuses: Optional[List[str]] = Query(default=None),
        start_date: Optional[str] = Query(default=None),
        end_date: Optional[str] = Query(default=None),
    ) -> None:
        self.insurance_types = insurance_types or None
        self.claim_statuses = claim_statuses or None
        self.start_date = start_date or None
        self.end_date = end_date or None

    def as_kwargs(self) -> Dict[str, Any]:
        return {
            "insurance_types": self.insurance_types,
            "claim_statuses": self.claim_statuses,
            "start_date": self.start_date,
            "end_date": self.end_date,
        }


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, examples=["What is the overall denial rate?"])
    model: Optional[str] = Field(default=None, description="Optional Ollama model override")


class SqlQueryRequest(BaseModel):
    sql: str = Field(
        ...,
        min_length=1,
        examples=["SELECT insurance_type, COUNT(*) AS claims FROM synthetic_claims GROUP BY insurance_type"],
    )


@app.get("/health", tags=["System"])
def health_check() -> Dict[str, Any]:
    """Check database and configured LLM provider connectivity."""
    db_ok, db_msg = test_connection()
    llm_ok, llm_msg = check_llm_health()
    provider = get_active_provider()
    model_name = get_active_model_name()
    return {
        "status": "ok" if db_ok else "degraded",
        "backend": config.database.backend,
        "provider": provider,
        "model": model_name,
        "database": {"ok": db_ok, "message": db_msg},
        "llm": {"ok": llm_ok, "message": llm_msg},
        "ollama": {"ok": llm_ok, "message": llm_msg},
    }


@app.get("/filters", tags=["Analytics"])
def filter_options() -> Dict[str, Any]:
    """Return distinct filter options and date bounds for the RCM dashboard."""
    return get_filter_options()


@app.get("/metrics", tags=["Analytics"])
def rcm_metrics(filters: DashboardFilters = Depends()) -> Dict[str, Any]:
    """Return executive Healthcare RCM KPIs."""
    kwargs = filters.as_kwargs()
    metrics = get_rcm_summary_metrics(**kwargs)
    if metrics is None:
        raise HTTPException(status_code=503, detail="Unable to load RCM metrics from database.")
    paid_claims = get_paid_claims_count(**kwargs)
    return {
        "total_claims": metrics.total_claims,
        "paid_claims": paid_claims,
        "total_billed": metrics.total_billed,
        "total_allowed": metrics.total_allowed,
        "total_paid": metrics.total_paid,
        "denied_claims": metrics.denied_claims,
        "denial_rate_pct": metrics.denial_rate_pct,
        "collection_rate_pct": metrics.collection_rate_pct,
        "revenue_gap": metrics.revenue_gap,
    }


@app.get("/analytics/weekly-trends", tags=["Analytics"])
def weekly_trends(filters: DashboardFilters = Depends()) -> List[Dict[str, Any]]:
    """Return weekly claim volume, paid/denied counts, and billed/paid revenue."""
    df = get_weekly_trends(**filters.as_kwargs())
    return df.to_dict(orient="records")


@app.get("/analytics/insurance", tags=["Analytics"])
def insurance_breakdown(filters: DashboardFilters = Depends()) -> List[Dict[str, Any]]:
    """Return claim volume, financials, collection rate, and denial rate by insurance type."""
    df = get_insurance_breakdown(**filters.as_kwargs())
    return df.to_dict(orient="records")


@app.get("/analytics/status", tags=["Analytics"])
def status_breakdown(filters: DashboardFilters = Depends()) -> List[Dict[str, Any]]:
    """Return claim counts grouped by claim_status."""
    df = get_claim_status_breakdown(**filters.as_kwargs())
    return df.to_dict(orient="records")


@app.get("/analytics/denials", tags=["Analytics"])
def denial_breakdown(
    limit: int = 8,
    filters: DashboardFilters = Depends(),
) -> List[Dict[str, Any]]:
    """Return top denial reason codes by claim count and billed exposure."""
    safe_limit = max(1, min(limit, config.safety.max_result_rows))
    df = get_denial_reason_breakdown(limit=safe_limit, **filters.as_kwargs())
    return df.to_dict(orient="records")


@app.get("/analytics/ar", tags=["Analytics"])
def ar_breakdown(filters: DashboardFilters = Depends()) -> List[Dict[str, Any]]:
    """Return Accounts Receivable breakdown with follow-up counts and unpaid exposure."""
    df = get_ar_status_breakdown(**filters.as_kwargs())
    return df.to_dict(orient="records")


@app.get("/claims/recent", tags=["Claims"])
def recent_claims(
    limit: int = 15,
    search_query: Optional[str] = Query(default=None),
    filters: DashboardFilters = Depends(),
) -> List[Dict[str, Any]]:
    """Return recent healthcare claims activity."""
    safe_limit = max(1, min(limit, config.safety.max_result_rows))
    df = get_recent_claims(limit=safe_limit, search_query=search_query, **filters.as_kwargs())
    return df.to_dict(orient="records")


@app.post("/chat", tags=["AI Chatbot"])
def chat(req: ChatRequest) -> Dict[str, Any]:
    """Run the Text-to-SQL + validation + explanation pipeline."""
    res = ask_chatbot(req.question, model=req.model)
    return {
        "success": res.success,
        "question": res.question,
        "validated_sql": res.validated_sql,
        "answer": res.answer,
        "row_count": res.row_count,
        "execution_time_ms": res.execution_time_ms,
        "rows": res.df.to_dict(orient="records") if res.df is not None else [],
        "error": res.error,
    }


@app.post("/query", tags=["Database"])
def run_validated_query(req: SqlQueryRequest) -> Dict[str, Any]:
    """Validate a SELECT query via SQLGlot AST and execute it read-only."""
    validation = validate_sql(req.sql)
    if not validation.is_valid or not validation.validated_sql:
        raise HTTPException(status_code=400, detail=validation.error)

    result = execute_safe_query(validation.validated_sql)
    if not result.success or result.df is None:
        raise HTTPException(status_code=400, detail=result.error)

    return {
        "validated_sql": validation.validated_sql,
        "row_count": result.row_count,
        "execution_time_ms": result.execution_time_ms,
        "rows": result.df.to_dict(orient="records"),
    }

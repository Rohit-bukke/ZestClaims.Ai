"""Reusable Streamlit UI components for ZestRCM AI."""

from typing import Optional

import streamlit as st

from ai.ollama_client import check_ollama_health
from config import config
from database.connection import test_connection
from services.chatbot_service import ChatbotResponse
from services.metrics_service import get_rcm_summary_metrics

EXAMPLE_QUESTIONS = [
    "What is the total billed amount and total paid amount?",
    "What is the overall denial rate?",
    "Compare billed amount versus paid amount by insurance type.",
    "Which reason codes occur most frequently for denied claims?",
    "Show monthly claim volume and total paid amount trends.",
    "Show the top 10 providers by total billed amount.",
    "How many claims require follow-up by AR status?",
]


def render_kpi_bar() -> None:
    """Render top-level Healthcare RCM KPI metrics."""
    metrics = get_rcm_summary_metrics()
    if metrics is None:
        return

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Claims", f"{metrics.total_claims:,}")
    c2.metric("Total Billed", f"${metrics.total_billed:,.2f}")
    c3.metric("Total Paid", f"${metrics.total_paid:,.2f}")
    c4.metric("Collection Rate", f"{metrics.collection_rate_pct:.2f}%")
    c5.metric("Denial Rate", f"{metrics.denial_rate_pct:.2f}%")


def render_sidebar() -> Optional[str]:
    """Render sidebar status indicators, example questions, and controls."""
    selected_example: Optional[str] = None

    with st.sidebar:
        st.header("System Status")

        db_ok, db_msg = test_connection()
        if db_ok:
            st.success(f"DB: {db_msg}")
        else:
            st.error(f"DB: {db_msg}")

        llm_ok, llm_msg = check_ollama_health()
        if llm_ok:
            st.success(f"LLM: {llm_msg}")
        else:
            st.warning(f"LLM: {llm_msg}")

        st.caption(
            f"Backend: `{config.database.backend}` | Model: `{config.ollama.model}`"
        )

        st.divider()
        st.subheader("Example Questions")
        for idx, question in enumerate(EXAMPLE_QUESTIONS):
            if st.button(question, key=f"example_{idx}", use_container_width=True):
                selected_example = question

        st.divider()
        if st.button("Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    return selected_example


def render_assistant_message(msg: dict, msg_index: int) -> None:
    """Render an assistant chat message with SQL, result table, and CSV export."""
    response: Optional[ChatbotResponse] = msg.get("response")
    if response is None:
        st.markdown(msg.get("content", ""))
        return

    if not response.success:
        st.error(response.error or "An unknown error occurred.")
        if response.generated_sql:
            with st.expander("Generated SQL (Blocked / Failed)"):
                st.code(response.generated_sql, language="sql")
        return

    st.markdown(response.answer)

    st.caption(
        f"Status: Executed | Rows: {response.row_count} | "
        f"Time: {response.execution_time_ms:.1f} ms"
    )

    if response.validated_sql:
        with st.expander("View Generated SQL"):
            st.code(response.validated_sql, language="sql")

    if response.df is not None and not response.df.empty:
        st.dataframe(response.df, use_container_width=True)
        csv_bytes = response.df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Results as CSV",
            data=csv_bytes,
            file_name=f"zestrcm_query_{msg_index}.csv",
            mime="text/csv",
            key=f"csv_download_{msg_index}",
        )

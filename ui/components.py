"""Reusable enterprise UI components for ZestClaims AI."""

from typing import Optional, Tuple

import streamlit as st

from ai.ollama_client import check_ollama_health
from config import config
from database.connection import test_connection
from services.chatbot_service import ChatbotResponse

EXAMPLE_QUESTIONS = [
    "What is the total billed amount and total paid amount?",
    "What is the overall denial rate?",
    "Compare billed amount versus paid amount by insurance type.",
    "Which reason codes occur most frequently for denied claims?",
    "Show monthly claim volume and total paid amount trends.",
    "Show the top 10 providers by total billed amount.",
]


@st.cache_data(ttl=30, show_spinner=False)
def _cached_db_health() -> Tuple[bool, str]:
    """Cache database health check for 30s to keep UI interactions responsive."""
    return test_connection()


@st.cache_data(ttl=30, show_spinner=False)
def _cached_llm_health() -> Tuple[bool, str]:
    """Cache Ollama health check for 30s to avoid blocking UI reruns."""
    return check_ollama_health()


def render_topbar(active_page: str) -> None:
    """Render glassmorphic top navigation bar with live status & theme toggle."""
    db_ok, _ = _cached_db_health()
    llm_ok, _ = _cached_llm_health()
    db_dot = "zc-dot-green" if db_ok else "zc-dot-red"
    llm_dot = "zc-dot-blue" if llm_ok else "zc-dot-amber"

    col_brand, col_ctrl = st.columns([5, 1], vertical_alignment="center")
    with col_brand:
        st.markdown(
            f"""
            <div class="zc-topbar">
                <div>
                    <div class="zc-brand-title">ZestClaims AI <span style="color:#2563EB;font-weight:500;">/ {active_page}</span></div>
                    <div class="zc-brand-sub">Enterprise Healthcare Revenue Cycle Analytics &amp; Local Text-to-SQL</div>
                </div>
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
                    <span class="zc-pill"><span class="{db_dot}"></span>{config.database.backend.upper()}</span>
                    <span class="zc-pill"><span class="{llm_dot}"></span>{config.ollama.model}</span>
                    <span class="zc-pill">RCM Admin</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_ctrl:
        st.toggle("Dark Mode", key="dark_mode", help="Switch between Light and Slate Dark workspace")


def render_sidebar() -> Tuple[str, Optional[str]]:
    """Render deep navy sidebar with navigation, system health, and quick prompts."""
    selected_example: Optional[str] = None

    with st.sidebar:
        st.markdown(
            """
            <div style="padding: 0.25rem 0 1rem 0;">
                <div style="font-size:1.15rem;font-weight:700;color:#FFFFFF;letter-spacing:-0.02em;">
                    ZestClaims<span style="color:#0D9488;">.AI</span>
                </div>
                <div style="font-size:0.75rem;color:#94A3B8;">Healthcare RCM Intelligence</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Navigation",
            options=["Overview Dashboard", "AI Claims Assistant"],
            label_visibility="collapsed",
        )

        st.divider()
        st.caption("SYSTEM HEALTH")
        db_ok, db_msg = _cached_db_health()
        if db_ok:
            st.success(f"DB: {db_msg}")
        else:
            st.error(f"DB: {db_msg}")

        llm_ok, llm_msg = _cached_llm_health()
        if llm_ok:
            st.success(f"LLM: {llm_msg}")
        else:
            st.warning(f"LLM: {llm_msg}")

        if page == "AI Claims Assistant":
            st.divider()
            st.caption("QUICK RCM PROMPTS")
            for idx, question in enumerate(EXAMPLE_QUESTIONS):
                if st.button(question, key=f"example_{idx}", use_container_width=True):
                    selected_example = question

            st.divider()
            if st.button("Clear Conversation", use_container_width=True):
                st.session_state.messages = []
                st.rerun()

    return page, selected_example


def render_assistant_welcome() -> Optional[str]:
    """Render an interactive welcome card with clickable RCM prompts when chat is empty."""
    st.markdown(
        """
        <div class="zc-welcome-hero">
            <div class="zc-welcome-title">AI Claims Assistant</div>
            <div class="zc-welcome-sub">
                Ask natural-language questions about claims, denials, payers, providers, or monthly trends.
                Every answer is backed by AST-validated read-only SQL against your database.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("SUGGESTED RCM QUESTIONS")
    clicked_prompt: Optional[str] = None
    cols = st.columns(2)
    for idx, question in enumerate(EXAMPLE_QUESTIONS):
        with cols[idx % 2]:
            if st.button(question, key=f"welcome_example_{idx}", use_container_width=True):
                clicked_prompt = question
    return clicked_prompt


def render_assistant_message(msg: dict, msg_index: int) -> None:
    """Render an assistant chat message clearly separating DB numbers from AI text."""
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

    # Clearly distinguish Verified DB Numbers vs AI Explanation
    answer_text = response.answer or ""
    if "**Verified Database Numbers:**" in answer_text:
        parts = answer_text.split("\n\n", 1)
        st.markdown('<span class="zc-badge-db">Verified Database Results</span>', unsafe_allow_html=True)
        st.markdown(parts[0])
        if len(parts) > 1 and parts[1].strip():
            st.markdown('<span class="zc-badge-ai">AI Explanation</span>', unsafe_allow_html=True)
            st.markdown(parts[1])
    else:
        st.markdown('<span class="zc-badge-ai">AI Explanation</span>', unsafe_allow_html=True)
        st.markdown(answer_text)

    st.caption(
        f"Executed in {response.execution_time_ms:.1f} ms • {response.row_count} row(s) returned"
    )

    if response.validated_sql:
        with st.expander("View Generated SQL"):
            st.code(response.validated_sql, language="sql")

    if response.df is not None and not response.df.empty:
        if st.session_state.get("dark_mode", False):
            html_table = response.df.to_html(index=False, classes="zc-table", border=0)
            st.markdown(f'<div class="zc-table-wrap">{html_table}</div>', unsafe_allow_html=True)
        else:
            st.dataframe(response.df, use_container_width=True, hide_index=True)
        csv_bytes = response.df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Export Results as CSV",
            data=csv_bytes,
            file_name=f"zestclaims_query_{msg_index}.csv",
            mime="text/csv",
            key=f"csv_download_{msg_index}",
        )

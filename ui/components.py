"""Reusable enterprise Emerald HUD UI components for ZestClaims AI."""

from typing import Callable, Optional, Tuple

import streamlit as st

from ai.llm_provider import check_llm_health, get_active_model_name
from config import config
from database.connection import test_connection
from services.chatbot_service import ChatbotResponse
from ui.styles import get_theme_palette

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
    """Cache active LLM health check for 30s to avoid blocking UI reruns."""
    return check_llm_health()


def render_topbar(active_page: str) -> None:
    """Render HUD top navigation bar with live status & theme toggle."""
    dark_mode = bool(st.session_state.get("dark_mode", False))
    db_ok, _ = _cached_db_health()
    llm_ok, _ = _cached_llm_health()
    db_dot = "zc-dot-green" if db_ok else "zc-dot-red"
    llm_dot = "zc-dot-blue" if llm_ok else "zc-dot-amber"
    mode_label = "DARK HUD" if dark_mode else "LIGHT HUD"

    col_brand, col_ctrl = st.columns([5, 1], vertical_alignment="center")
    with col_brand:
        st.markdown(
            f"""
            <div class="zc-topbar">
                <div class="zc-brand-row">
                    <div class="zc-brand-hex">◈</div>
                    <div>
                        <div class="zc-brand-title">ZestClaims AI <span class="zc-brand-accent">/ {active_page}</span></div>
                        <div class="zc-brand-sub">Enterprise Healthcare Revenue Cycle Telemetry &amp; Local Text-to-SQL</div>
                    </div>
                </div>
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
                    <span class="zc-pill"><span class="{db_dot}"></span>{config.database.backend.upper()}</span>
                    <span class="zc-pill"><span class="{llm_dot}"></span>{get_active_model_name()}</span>
                    <span class="zc-pill">{mode_label}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_ctrl:
        st.toggle("Dark Mode", key="dark_mode", help="Switch between Mint Light HUD and Obsidian Emerald Dark HUD")


def render_sidebar() -> str:
    """Render cohesive emerald-graded sidebar focused on dashboard navigation & telemetry."""
    dark_mode = bool(st.session_state.get("dark_mode", False))
    p = get_theme_palette(dark_mode=dark_mode)

    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding: 0.25rem 0 0.85rem 0; border-bottom: 1px solid {p['sidebar_border']}; margin-bottom: 0.75rem;">
                <div style="font-family:'Space Grotesk','Inter',sans-serif;font-size:1.18rem;font-weight:700;color:{p['sidebar_text']};letter-spacing:-0.02em;">
                    <span style="color:{p['accent']};">◈</span> ZestClaims<span style="color:{p['accent']};">.AI</span>
                </div>
                <div style="font-size:0.74rem;color:{p['sidebar_muted']};margin-top:2px;">Healthcare RCM Intelligence</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption("NAVIGATION")
        page = st.radio(
            "Navigation",
            options=["Overview Dashboard"],
            label_visibility="collapsed",
        )

        st.divider()
        st.caption("SYSTEM TELEMETRY")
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

    return page


def render_assistant_welcome() -> Optional[str]:
    """Render a compact HUD welcome card with clickable RCM prompts inside the floating assistant."""
    st.markdown(
        """
        <div class="zc-welcome-hero" style="padding: 0.9rem 1rem; margin-bottom: 0.65rem;">
            <div class="zc-welcome-title" style="font-size: 1rem;">Ask ZestClaims AI</div>
            <div class="zc-welcome-sub" style="font-size: 0.8rem;">
                Query claims, denials, payers, providers, or trends via AST-validated SQL.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("SUGGESTED RCM QUESTIONS")
    clicked_prompt: Optional[str] = None
    for idx, question in enumerate(EXAMPLE_QUESTIONS):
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


def render_floating_assistant(ask_fn: Callable[[str], ChatbotResponse]) -> None:
    """Render a sticky bottom-right floating AI Claims Assistant button and chat drawer."""
    if "ai_drawer_open" not in st.session_state:
        st.session_state.ai_drawer_open = False

    is_open = bool(st.session_state.ai_drawer_open)

    # Floating sticky toggle button (FAB)
    with st.container(border=False, key="zc_fab_wrap"):
        fab_label = "✕ Close AI Assistant" if is_open else "◈ AI Claims Assistant"
        if st.button(fab_label, key="zc_fab_btn"):
            st.session_state.ai_drawer_open = not is_open
            st.rerun()

    if not is_open:
        return

    # Sticky floating chat drawer
    with st.container(border=False, key="zc_ai_drawer"):
        h_left, h_clear, h_close = st.columns([5, 2, 1], vertical_alignment="center")
        with h_left:
            st.markdown(
                '<div class="zc-section-title" style="margin:0;">◈ AI Claims Assistant</div>',
                unsafe_allow_html=True,
            )
        with h_clear:
            if st.session_state.messages and st.button("Clear", key="zc_drawer_clear", use_container_width=True):
                st.session_state.messages = []
                st.rerun()
        with h_close:
            if st.button("✕", key="zc_drawer_close", use_container_width=True):
                st.session_state.ai_drawer_open = False
                st.rerun()

        welcome_example: Optional[str] = None
        with st.container(height=360, border=False, key="zc_ai_scroll"):
            if not st.session_state.messages:
                welcome_example = render_assistant_welcome()
            else:
                for idx, msg in enumerate(st.session_state.messages):
                    with st.chat_message(msg["role"]):
                        if msg["role"] == "user":
                            st.markdown(msg["content"])
                        else:
                            render_assistant_message(msg, idx)

        user_prompt = st.chat_input(
            "Ask about revenue, denials, payers, or trends...",
            key="floating_chat_input",
        )
        active_question = welcome_example or user_prompt
        if active_question:
            st.session_state.messages.append({"role": "user", "content": active_question})
            with st.spinner("Generating SQL and querying database..."):
                response = ask_fn(active_question)
            st.session_state.messages.append({"role": "assistant", "response": response})
            st.rerun()

"""ZestClaims AI — Enterprise Healthcare RCM Analytics & Local AI Platform."""

import logging
import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import config
from services.chatbot_service import ask_chatbot
from ui.components import render_assistant_message, render_sidebar, render_topbar
from ui.dashboard import render_dashboard
from ui.styles import inject_theme_css

logging.basicConfig(
    level=getattr(logging, config.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

st.set_page_config(
    page_title="ZestClaims AI — Healthcare RCM Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False
if "messages" not in st.session_state:
    st.session_state.messages = []

inject_theme_css(dark_mode=st.session_state.dark_mode)
active_page, selected_example = render_sidebar()
render_topbar(active_page)

if active_page == "Overview Dashboard":
    render_dashboard()
else:
    if not st.session_state.messages and not selected_example:
        st.info(
            "Ask any natural-language question about claims, denials, payers, or monthly trends—or pick a Quick RCM Prompt from the sidebar."
        )

    for idx, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            if msg["role"] == "user":
                st.markdown(msg["content"])
            else:
                render_assistant_message(msg, idx)

    user_prompt = st.chat_input("Ask ZestClaims AI about revenue, denials, payers, or trends...")
    active_question = selected_example or user_prompt

    if active_question:
        st.session_state.messages.append({"role": "user", "content": active_question})
        with st.chat_message("user"):
            st.markdown(active_question)

        with st.chat_message("assistant"):
            with st.spinner("Generating SQL, validating AST, and querying database..."):
                response = ask_chatbot(active_question)
            assistant_msg = {"role": "assistant", "response": response}
            st.session_state.messages.append(assistant_msg)
            render_assistant_message(assistant_msg, len(st.session_state.messages) - 1)

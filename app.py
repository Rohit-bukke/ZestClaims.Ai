"""ZestRCM AI — Local Healthcare Claims Database Chatbot (Streamlit App)."""

import logging
import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import config
from services.chatbot_service import ask_chatbot
from ui.components import render_assistant_message, render_kpi_bar, render_sidebar

logging.basicConfig(
    level=getattr(logging, config.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

st.set_page_config(
    page_title="ZestRCM AI",
    page_icon="🏥",
    layout="wide",
)

st.title("ZestRCM AI")
st.caption(
    "Local, open-source healthcare claims database chatbot powered by Ollama + SQLite (synthetic data only)."
)
render_kpi_bar()

if "messages" not in st.session_state:
    st.session_state.messages = []

selected_example = render_sidebar()

for idx, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            render_assistant_message(msg, idx)

user_prompt = st.chat_input("Ask a question about healthcare claims...")
active_question = selected_example or user_prompt

if active_question:
    st.session_state.messages.append({"role": "user", "content": active_question})
    with st.chat_message("user"):
        st.markdown(active_question)

    with st.chat_message("assistant"):
        with st.spinner("Generating SQL, validating, and querying claims..."):
            response = ask_chatbot(active_question)
        assistant_msg = {"role": "assistant", "response": response}
        st.session_state.messages.append(assistant_msg)
        render_assistant_message(assistant_msg, len(st.session_state.messages) - 1)

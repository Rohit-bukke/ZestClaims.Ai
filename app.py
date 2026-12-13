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
from ui.components import render_floating_assistant, render_sidebar, render_topbar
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
if "ai_drawer_open" not in st.session_state:
    st.session_state.ai_drawer_open = False

inject_theme_css(dark_mode=st.session_state.dark_mode)
active_page = render_sidebar()
render_topbar(active_page)
render_dashboard()
render_floating_assistant(ask_chatbot)

"""Enterprise SaaS design system & CSS for ZestClaims AI."""

import streamlit as st


def inject_theme_css(dark_mode: bool = False) -> None:
    """Inject Linear/Stripe/Vercel/Bento inspired CSS into Streamlit."""
    bg_main = "#0B1120" if dark_mode else "#F8FAFC"
    bg_card = "#111827" if dark_mode else "#FFFFFF"
    bg_subtle = "#1E293B" if dark_mode else "#F1F5F9"
    text_primary = "#F8FAFC" if dark_mode else "#0F172A"
    text_muted = "#94A3B8" if dark_mode else "#475569"
    border_color = "#1E293B" if dark_mode else "#CBD5E1"
    glass_bg = "rgba(17, 24, 39, 0.85)" if dark_mode else "rgba(255, 255, 255, 0.90)"

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            -webkit-font-smoothing: antialiased;
        }}

        /* Main workspace */
        .stApp {{
            background-color: {bg_main};
            color: {text_primary};
            transition: background-color 200ms ease, color 200ms ease;
        }}
        [data-testid="stHeader"] {{
            background: transparent !important;
        }}
        [data-testid="stHeader"] button,
        [data-testid="stHeader"] svg {{
            color: {text_primary} !important;
            fill: currentColor;
        }}
        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
        }}

        /* Scope main-area text colors strictly to stMain so sidebar is never overridden */
        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        [data-testid="stMain"] label,
        [data-testid="stMain"] [data-testid="stMarkdownContainer"],
        [data-testid="stMain"] [data-testid="stChatMessage"] div,
        [data-testid="stMain"] [data-testid="stChatMessage"] span,
        [data-testid="stMain"] [data-testid="stExpander"] summary,
        [data-testid="stMain"] [data-testid="stExpander"] summary span,
        [data-testid="stMain"] [data-testid="stExpander"] summary p,
        [data-testid="stMain"] [data-testid="stExpander"] svg {{
            color: {text_primary} !important;
        }}
        .stSpinner,
        .stSpinner *,
        [data-testid="stSpinner"],
        [data-testid="stSpinner"] *,
        [data-testid="stMain"] .stSpinner,
        [data-testid="stMain"] .stSpinner * {{
            color: {"#CBD5E1" if dark_mode else "#334155"} !important;
            -webkit-text-fill-color: {"#CBD5E1" if dark_mode else "#334155"} !important;
        }}
        [data-testid="stMain"] [data-testid="stExpander"] {{
            background-color: {bg_card} !important;
            border: 1px solid {border_color} !important;
            border-radius: 10px;
        }}
        [data-testid="stMain"] [data-testid="stAlert"],
        [data-testid="stMain"] [data-testid="stAlert"] > div {{
            background-color: {bg_card} !important;
            border: 1px solid {border_color} !important;
            color: {text_primary} !important;
        }}
        [data-testid="stMain"] [data-testid="stAlert"] p {{
            color: {text_primary} !important;
        }}
        [data-testid="stMain"] [data-testid="stCaptionContainer"],
        [data-testid="stMain"] [data-testid="stCaptionContainer"] p,
        [data-testid="stMain"] small {{
            color: {text_muted} !important;
        }}

        /* Main-area inputs, selects, buttons, and chat input */
        [data-testid="stMain"] [data-baseweb="select"],
        [data-testid="stMain"] [data-baseweb="select"] div,
        [data-testid="stMain"] [data-baseweb="input"],
        [data-testid="stMain"] [data-baseweb="input"] div,
        [data-testid="stMain"] [data-baseweb="base-input"],
        [data-testid="stMain"] [data-baseweb="base-input"] div,
        [data-testid="stMain"] [data-testid="stDateInput"] div,
        [data-testid="stMain"] [data-testid="stMultiSelect"] div,
        [data-testid="stMain"] [data-testid="stSelectbox"] div,
        [data-testid="stMain"] [data-testid="stDateInput"] input,
        [data-testid="stMain"] [data-testid="stDateInput"] span,
        [data-testid="stMain"] input,
        [data-testid="stMain"] textarea {{
            background-color: {bg_card} !important;
            color: {text_primary} !important;
            -webkit-text-fill-color: {text_primary} !important;
            border-color: {border_color} !important;
        }}
        [data-testid="stMain"] input::placeholder,
        [data-testid="stMain"] textarea::placeholder {{
            color: {text_muted} !important;
            opacity: 1 !important;
        }}
        [data-testid="stMain"] [data-baseweb="select"] span,
        [data-testid="stMain"] [data-baseweb="select"] div,
        [data-testid="stMain"] [data-baseweb="select"] svg,
        [data-testid="stMain"] [data-testid="stDateInput"] svg {{
            color: {text_primary} !important;
            fill: {text_primary} !important;
        }}
        [data-testid="stMain"] [data-baseweb="tag"],
        [data-testid="stMain"] [data-baseweb="tag"] div,
        [data-testid="stMain"] [data-baseweb="tag"] span {{
            background-color: {bg_subtle} !important;
            color: {text_primary} !important;
            border-color: {border_color} !important;
        }}
        [data-testid="stAppViewContainer"] button[data-testid^="stBaseButton"],
        [data-testid="stAppViewContainer"] .stButton > button,
        [data-testid="stAppViewContainer"] .stDownloadButton > button {{
            background: {bg_card} !important;
            background-color: {bg_card} !important;
            color: {text_primary} !important;
            border: 1px solid {border_color} !important;
            border-radius: 8px;
            font-weight: 500;
            transition: all 160ms ease;
        }}
        [data-testid="stAppViewContainer"] button[data-testid^="stBaseButton"] *,
        [data-testid="stAppViewContainer"] .stButton > button *,
        [data-testid="stAppViewContainer"] .stDownloadButton > button * {{
            color: {text_primary} !important;
        }}
        [data-testid="stAppViewContainer"] button[data-testid^="stBaseButton"]:hover,
        [data-testid="stAppViewContainer"] .stButton > button:hover,
        [data-testid="stAppViewContainer"] .stDownloadButton > button:hover {{
            background: {bg_subtle} !important;
            background-color: {bg_subtle} !important;
            border-color: #2563EB !important;
            color: #2563EB !important;
        }}
        [data-testid="stAppViewContainer"] button[data-testid^="stBaseButton"]:hover *,
        [data-testid="stAppViewContainer"] .stButton > button:hover *,
        [data-testid="stAppViewContainer"] .stDownloadButton > button:hover * {{
            color: #2563EB !important;
        }}

        /* Toggle switch & tooltip icon contrast in Light/Dark Mode */
        [data-testid="stTooltipIcon"] svg,
        [data-testid="stMain"] [data-testid="stTooltipIcon"] svg {{
            color: {text_muted} !important;
            stroke: {text_muted} !important;
        }}
        [data-testid="stMain"] [data-baseweb="checkbox"] > div:first-child {{
            background-color: {"#334155" if dark_mode else "#94A3B8"} !important;
            border: 1px solid {border_color} !important;
        }}

        /* Bottom chat input bar */
        [data-testid="stBottom"],
        [data-testid="stBottom"] > div {{
            background-color: {bg_main} !important;
        }}
        [data-testid="stChatInput"],
        [data-testid="stChatInput"] > div,
        [data-testid="stChatInput"] > div > div {{
            background-color: {bg_card} !important;
            border-color: {border_color} !important;
            border-radius: 12px;
        }}
        [data-testid="stChatInput"] button {{
            background-color: {bg_subtle} !important;
            color: {text_primary} !important;
            border: 1px solid {border_color} !important;
        }}
        [data-testid="stChatInput"] button svg {{
            color: {text_primary} !important;
            fill: {text_primary} !important;
        }}
        [data-testid="stChatInput"] textarea {{
            color: {text_primary} !important;
            background-color: {bg_card} !important;
        }}
        [data-testid="stChatInput"] textarea::placeholder {{
            color: {text_muted} !important;
            opacity: 1 !important;
        }}

        /* Deep Navy Enterprise Sidebar (high-specificity selectors) */
        [data-testid="stSidebar"] {{
            background-color: #0F172A !important;
            border-right: 1px solid #1E293B;
        }}
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] div,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
            color: #E2E8F0 !important;
        }}
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
            color: #94A3B8 !important;
            font-weight: 600;
            letter-spacing: 0.05em;
        }}
        [data-testid="stSidebar"] [data-testid="stAlert"],
        [data-testid="stSidebar"] [data-testid="stAlert"] > div,
        [data-testid="stSidebar"] .stAlert,
        [data-testid="stSidebar"] .stAlert > div {{
            background-color: #1E293B !important;
            border: 1px solid #334155 !important;
            color: #F8FAFC !important;
        }}
        [data-testid="stSidebar"] .stAlert p,
        [data-testid="stSidebar"] [data-testid="stAlert"] p {{
            color: #F8FAFC !important;
        }}
        [data-testid="stSidebar"] button[data-testid^="stBaseButton"],
        [data-testid="stSidebar"] .stButton > button {{
            background: rgba(255, 255, 255, 0.06) !important;
            background-color: rgba(255, 255, 255, 0.06) !important;
            border: 1px solid rgba(148, 163, 184, 0.25) !important;
            color: #F1F5F9 !important;
            border-radius: 8px;
            font-size: 0.85rem;
            font-weight: 500;
            transition: all 180ms ease;
            text-align: left;
        }}
        [data-testid="stSidebar"] button[data-testid^="stBaseButton"] *,
        [data-testid="stSidebar"] .stButton > button * {{
            color: #F1F5F9 !important;
        }}
        [data-testid="stSidebar"] button[data-testid^="stBaseButton"]:hover,
        [data-testid="stSidebar"] .stButton > button:hover {{
            background: rgba(37, 99, 235, 0.25) !important;
            background-color: rgba(37, 99, 235, 0.25) !important;
            border-color: #3B82F6 !important;
            color: #FFFFFF !important;
            transform: translateY(-1px);
        }}

        /* Top Glass Header */
        .zc-topbar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.75rem;
            padding: 0.85rem 1.25rem;
            background: {glass_bg};
            backdrop-filter: blur(10px);
            border: 1px solid {border_color};
            border-radius: 12px;
            margin-bottom: 1.25rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
        }}
        .zc-brand-title {{
            font-size: 1.1rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: {text_primary} !important;
        }}
        .zc-brand-sub {{
            font-size: 0.78rem;
            color: {text_muted} !important;
        }}
        .zc-pill {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            background: {bg_subtle};
            color: {text_primary} !important;
            border: 1px solid {border_color};
        }}
        .zc-dot-green {{
            width: 7px; height: 7px; border-radius: 50%;
            background: #0D9488; display: inline-block;
        }}
        .zc-dot-blue {{
            width: 7px; height: 7px; border-radius: 50%;
            background: #2563EB; display: inline-block;
        }}
        .zc-dot-amber {{
            width: 7px; height: 7px; border-radius: 50%;
            background: #F59E0B; display: inline-block;
        }}
        .zc-dot-red {{
            width: 7px; height: 7px; border-radius: 50%;
            background: #DC2626; display: inline-block;
        }}

        /* Bento KPI Cards */
        .zc-kpi-card {{
            background: {bg_card};
            border: 1px solid {border_color};
            border-top: 3px solid #2563EB;
            border-radius: 12px;
            padding: 1rem 1.15rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
            transition: transform 180ms ease, box-shadow 180ms ease, border-color 180ms ease;
            height: 100%;
        }}
        .zc-kpi-card.warn-accent {{
            border-top-color: #DC2626;
        }}
        .zc-kpi-card.teal-accent {{
            border-top-color: #0D9488;
        }}
        .zc-kpi-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08);
            border-color: #2563EB;
        }}
        .zc-kpi-label {{
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {text_muted} !important;
            margin-bottom: 0.35rem;
        }}
        .zc-kpi-value {{
            font-size: 1.5rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            font-variant-numeric: tabular-nums;
            color: {text_primary} !important;
            line-height: 1.2;
        }}
        .zc-kpi-delta {{
            font-size: 0.75rem;
            font-weight: 500;
            margin-top: 0.35rem;
            color: #0D9488 !important;
        }}
        .zc-kpi-delta.warn {{
            color: #DC2626 !important;
        }}

        /* Section Cards & Welcome Hero */
        .zc-section-title {{
            font-size: 0.95rem;
            font-weight: 600;
            color: {text_primary} !important;
            margin-bottom: 0.5rem;
            letter-spacing: -0.01em;
        }}
        .zc-card {{
            background: {bg_card};
            border: 1px solid {border_color};
            border-radius: 12px;
            padding: 1rem 1.25rem;
            margin-bottom: 1rem;
        }}
        .zc-welcome-hero {{
            background: {bg_card};
            border: 1px solid {border_color};
            border-radius: 14px;
            padding: 1.5rem 1.75rem;
            margin-bottom: 1rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }}
        .zc-welcome-title {{
            font-size: 1.2rem;
            font-weight: 700;
            color: {text_primary} !important;
            margin-bottom: 0.35rem;
            letter-spacing: -0.02em;
        }}
        .zc-welcome-sub {{
            font-size: 0.88rem;
            color: {text_muted} !important;
            margin-bottom: 0;
        }}

        /* Dark/Light Styled Data Tables */
        .zc-table-wrap {{
            max-height: 400px;
            overflow: auto;
            background: {bg_card};
            border: 1px solid {border_color};
            border-radius: 10px;
            margin-bottom: 0.75rem;
        }}
        .zc-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.85rem;
            font-variant-numeric: tabular-nums;
            color: {text_primary};
        }}
        .zc-table thead th {{
            position: sticky;
            top: 0;
            background: {bg_subtle};
            color: {text_muted};
            font-weight: 600;
            text-align: left;
            padding: 0.6rem 0.85rem;
            border-bottom: 1px solid {border_color};
            white-space: nowrap;
        }}
        .zc-table tbody td {{
            padding: 0.55rem 0.85rem;
            border-bottom: 1px solid {border_color};
            color: {text_primary};
            white-space: nowrap;
        }}
        .zc-table tbody tr:hover {{
            background: {bg_subtle};
        }}

        /* AI vs DB Distinction Badges */
        .zc-badge-db {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 0.72rem;
            font-weight: 600;
            background: rgba(13, 148, 136, 0.14);
            color: #0D9488 !important;
            border: 1px solid rgba(13, 148, 136, 0.30);
            margin-bottom: 0.35rem;
        }}
        .zc-badge-ai {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 0.72rem;
            font-weight: 600;
            background: rgba(37, 99, 235, 0.14);
            color: #3B82F6 !important;
            border: 1px solid rgba(37, 99, 235, 0.30);
            margin-bottom: 0.35rem;
        }}

        /* Hide default Streamlit footer/menu clutter */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        </style>
        """,
        unsafe_allow_html=True,
    )

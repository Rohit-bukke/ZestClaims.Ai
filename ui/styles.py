"""Enterprise SaaS design system & CSS for ZestClaims AI."""

import streamlit as st


def inject_theme_css(dark_mode: bool = False) -> None:
    """Inject Linear/Stripe/Vercel/Bento inspired CSS into Streamlit."""
    bg_main = "#0B1120" if dark_mode else "#F8FAFC"
    bg_card = "#111827" if dark_mode else "#FFFFFF"
    bg_subtle = "#1E293B" if dark_mode else "#F1F5F9"
    text_primary = "#F8FAFC" if dark_mode else "#0F172A"
    text_muted = "#94A3B8" if dark_mode else "#64748B"
    border_color = "#1E293B" if dark_mode else "#E2E8F0"
    glass_bg = "rgba(17, 24, 39, 0.78)" if dark_mode else "rgba(255, 255, 255, 0.82)"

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

        /* Deep Navy Enterprise Sidebar */
        [data-testid="stSidebar"] {{
            background-color: #0F172A !important;
            border-right: 1px solid #1E293B;
        }}
        [data-testid="stSidebar"] * {{
            color: #E2E8F0;
        }}
        [data-testid="stSidebar"] .stButton > button {{
            background-color: rgba(255, 255, 255, 0.04);
            border: 1px solid rgba(148, 163, 184, 0.18);
            color: #E2E8F0;
            border-radius: 8px;
            font-size: 0.85rem;
            font-weight: 500;
            transition: all 180ms ease;
            text-align: left;
        }}
        [data-testid="stSidebar"] .stButton > button:hover {{
            background-color: rgba(37, 99, 235, 0.18);
            border-color: #2563EB;
            color: #FFFFFF;
            transform: translateY(-1px);
        }}

        /* Top Glass Header */
        .zc-topbar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.85rem 1.25rem;
            background: {glass_bg};
            backdrop-filter: blur(10px);
            border: 1px solid {border_color};
            border-radius: 12px;
            margin-bottom: 1.25rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }}
        .zc-brand-title {{
            font-size: 1.1rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: {text_primary};
        }}
        .zc-brand-sub {{
            font-size: 0.78rem;
            color: {text_muted};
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
            color: {text_primary};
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

        /* Bento KPI Cards */
        .zc-kpi-card {{
            background: {bg_card};
            border: 1px solid {border_color};
            border-radius: 12px;
            padding: 1rem 1.15rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
            transition: transform 180ms ease, box-shadow 180ms ease, border-color 180ms ease;
        }}
        .zc-kpi-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06);
            border-color: #2563EB;
        }}
        .zc-kpi-label {{
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: {text_muted};
            margin-bottom: 0.35rem;
        }}
        .zc-kpi-value {{
            font-size: 1.55rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: {text_primary};
            line-height: 1.2;
        }}
        .zc-kpi-delta {{
            font-size: 0.75rem;
            font-weight: 500;
            margin-top: 0.35rem;
            color: #0D9488;
        }}
        .zc-kpi-delta.warn {{
            color: #DC2626;
        }}

        /* Section Cards */
        .zc-section-title {{
            font-size: 0.95rem;
            font-weight: 600;
            color: {text_primary};
            margin-bottom: 0.5rem;
            letter-spacing: -0.01em;
        }}

        /* AI vs DB Distinction Badges */
        .zc-badge-db {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 0.72rem;
            font-weight: 600;
            background: rgba(13, 148, 136, 0.12);
            color: #0D9488;
            border: 1px solid rgba(13, 148, 136, 0.25);
            margin-bottom: 0.35rem;
        }}
        .zc-badge-ai {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 0.72rem;
            font-weight: 600;
            background: rgba(37, 99, 235, 0.12);
            color: #2563EB;
            border: 1px solid rgba(37, 99, 235, 0.25);
            margin-bottom: 0.35rem;
        }}

        /* Hide default Streamlit footer/menu clutter */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        </style>
        """,
        unsafe_allow_html=True,
    )

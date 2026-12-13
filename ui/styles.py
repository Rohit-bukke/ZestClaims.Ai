"""SciFi Emerald HUD design system & dual-mode CSS for ZestClaims AI."""

import streamlit as st


def get_theme_palette(dark_mode: bool = False) -> dict[str, str]:
    """Return consistent emerald-graded design tokens for Light and Dark modes."""
    if dark_mode:
        return {
            "bg_main": "#061210",
            "bg_glow": (
                "radial-gradient(ellipse at 22% 0%, rgba(16, 242, 180, 0.10), transparent 55%), "
                "radial-gradient(ellipse at 82% 8%, rgba(20, 184, 166, 0.08), transparent 45%)"
            ),
            "bg_card": "#0A1C19",
            "bg_card_alpha": "rgba(10, 28, 25, 0.90)",
            "bg_subtle": "#102A26",
            "bg_sidebar": "#081715",
            "sidebar_border": "rgba(45, 212, 191, 0.16)",
            "sidebar_text": "#DDF7F0",
            "sidebar_muted": "#729E95",
            "sidebar_pill_bg": "rgba(16, 242, 180, 0.13)",
            "sidebar_alert_bg": "#0F2925",
            "text_primary": "#E8FAF4",
            "text_muted": "#7AA69D",
            "border_color": "rgba(45, 212, 191, 0.20)",
            "border_solid": "#153A34",
            "accent": "#10F2B4",
            "accent_secondary": "#2DD4BF",
            "accent_soft": "rgba(16, 242, 180, 0.14)",
            "warn": "#FF5C77",
            "warn_soft": "rgba(255, 92, 119, 0.15)",
            "grid_line": "#133530",
            "glass_bg": "rgba(9, 25, 22, 0.88)",
            "track_bg": "rgba(16, 242, 180, 0.14)",
        }
    return {
        "bg_main": "#F1F9F6",
        "bg_glow": (
            "radial-gradient(ellipse at 22% 0%, rgba(16, 185, 129, 0.10), transparent 55%), "
            "radial-gradient(ellipse at 82% 8%, rgba(13, 148, 136, 0.07), transparent 45%)"
        ),
        "bg_card": "#FFFFFF",
        "bg_card_alpha": "rgba(255, 255, 255, 0.94)",
        "bg_subtle": "#E6F4EF",
        "bg_sidebar": "#E4F3ED",
        "sidebar_border": "#C1E0D4",
        "sidebar_text": "#0B2520",
        "sidebar_muted": "#4B736A",
        "sidebar_pill_bg": "rgba(5, 150, 105, 0.14)",
        "sidebar_alert_bg": "#FFFFFF",
        "text_primary": "#0B2520",
        "text_muted": "#496F66",
        "border_color": "#C2E1D5",
        "border_solid": "#C2E1D5",
        "accent": "#059669",
        "accent_secondary": "#0D9488",
        "accent_soft": "rgba(5, 150, 105, 0.12)",
        "warn": "#E11D48",
        "warn_soft": "rgba(225, 29, 72, 0.12)",
        "grid_line": "#D4ECE3",
        "glass_bg": "rgba(255, 255, 255, 0.90)",
        "track_bg": "#D4ECE3",
    }


def inject_theme_css(dark_mode: bool = False) -> None:
    """Inject SciFi Emerald HUD CSS (Dark & matching Light mode) into Streamlit."""
    p = get_theme_palette(dark_mode=dark_mode)
    tick = p["accent"]
    tick_css = (
        f"linear-gradient({tick}, {tick}) top left / 10px 1.5px no-repeat, "
        f"linear-gradient({tick}, {tick}) top left / 1.5px 10px no-repeat, "
        f"linear-gradient({tick}, {tick}) top right / 10px 1.5px no-repeat, "
        f"linear-gradient({tick}, {tick}) top right / 1.5px 10px no-repeat, "
        f"linear-gradient({tick}, {tick}) bottom left / 10px 1.5px no-repeat, "
        f"linear-gradient({tick}, {tick}) bottom left / 1.5px 10px no-repeat, "
        f"linear-gradient({tick}, {tick}) bottom right / 10px 1.5px no-repeat, "
        f"linear-gradient({tick}, {tick}) bottom right / 1.5px 10px no-repeat"
    )

    st.html(
        f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    -webkit-font-smoothing: antialiased;
}}

/* Main HUD Canvas */
.stApp {{
    background-color: {p["bg_main"]} !important;
    background-image: {p["bg_glow"]} !important;
    color: {p["text_primary"]};
    transition: background-color 220ms ease, color 220ms ease;
}}
[data-testid="stHeader"] {{
    background: transparent !important;
}}
[data-testid="stHeader"] button,
[data-testid="stHeader"] svg {{
    color: {p["text_primary"]} !important;
}}
.block-container {{
    padding-top: 1.25rem;
    padding-bottom: 5.5rem;
}}

/* Main-area text colors (scoped to stMain so sidebar keeps its own palette) */
[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] label,
[data-testid="stMain"] [data-testid="stMarkdownContainer"],
[data-testid="stMain"] [data-testid="stExpander"] summary,
[data-testid="stMain"] [data-testid="stExpander"] summary span,
[data-testid="stMain"] [data-testid="stExpander"] summary p {{
    color: {p["text_primary"]} !important;
}}
.stSpinner,
.stSpinner *,
[data-testid="stSpinner"],
[data-testid="stSpinner"] *,
[data-testid="stMain"] .stSpinner,
[data-testid="stMain"] .stSpinner * {{
    color: {p["text_muted"]} !important;
    -webkit-text-fill-color: {p["text_muted"]} !important;
}}
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
[data-testid="stMain"] small {{
    color: {p["text_muted"]} !important;
}}
[data-testid="stMain"] [data-testid="stExpander"] {{
    background-color: {p["bg_card"]} !important;
    border: 1px solid {p["border_color"]} !important;
    border-radius: 10px;
}}

/* Alerts & Notifications (Streamlit 1.68 uses stAlertContainer + stAlertContent*) */
[data-testid="stMain"] [data-testid="stAlertContainer"],
[data-testid="stMain"] .stAlertContainer,
[data-testid="stMain"] [data-testid="stAlert"],
[data-testid="stMain"] [data-testid="stNotification"],
[data-testid="stMain"] [data-baseweb="notification"] {{
    background: {p["bg_subtle"]} !important;
    background-color: {p["bg_subtle"]} !important;
    border: 1px solid {p["border_color"]} !important;
    color: {p["text_primary"]} !important;
    border-radius: 10px !important;
}}
[data-testid="stMain"] [data-testid="stAlertContainer"] *,
[data-testid="stMain"] [data-testid^="stAlertContent"] *,
[data-testid="stMain"] [data-testid="stAlertContainer"] a {{
    color: {p["text_primary"]} !important;
}}

/* Chat Messages (Streamlit 1.68 Vo + Ho) */
.stApp [data-testid="stChatMessage"],
.stApp .stChatMessage {{
    background: {p["bg_card_alpha"]} !important;
    background-color: {p["bg_card_alpha"]} !important;
    border: 1px solid {p["border_color"]} !important;
    border-radius: 10px !important;
    padding: 0.75rem 1rem !important;
    margin-bottom: 0.65rem !important;
}}
.stApp [data-testid="stChatMessageContent"],
.stApp [data-testid="stChatMessageContent"] p,
.stApp [data-testid="stChatMessageContent"] span,
.stApp [data-testid="stChatMessageContent"] div,
.stApp [data-testid="stChatMessageContent"] li {{
    color: {p["text_primary"]} !important;
}}

/* Explicit HUD Telemetry Card Containers only (avoid outer page wrapper) */
[data-testid="stMain"] [class*="st-key-hud_"] {{
    background-color: {p["bg_card_alpha"]} !important;
    background-image: {tick_css} !important;
    border: 1px solid {p["border_color"]} !important;
    border-radius: 10px !important;
    padding: 0.9rem 1rem !important;
    box-shadow: 0 4px 20px rgba(0, 0, 0, {"0.28" if dark_mode else "0.04"});
}}

/* Floating Sticky AI Claims Assistant FAB & Drawer */
[data-testid="stMain"] [class*="st-key-zc_fab_wrap"] {{
    position: fixed !important;
    bottom: 22px !important;
    right: 26px !important;
    z-index: 9999 !important;
    width: auto !important;
}}
[data-testid="stMain"] [class*="st-key-zc_fab_wrap"] button {{
    background: {p["accent"]} !important;
    background-color: {p["accent"]} !important;
    color: #041511 !important;
    border: 1px solid {p["accent"]} !important;
    border-radius: 999px !important;
    padding: 0.55rem 1.2rem !important;
    font-weight: 700 !important;
    box-shadow: 0 8px 26px rgba(0, 0, 0, {"0.45" if dark_mode else "0.18"}) !important;
}}
[data-testid="stMain"] [class*="st-key-zc_fab_wrap"] button * {{
    color: #041511 !important;
}}
[data-testid="stMain"] [class*="st-key-zc_fab_wrap"] button:hover {{
    filter: brightness(1.06);
    transform: translateY(-2px);
}}
[data-testid="stMain"] [class*="st-key-zc_ai_drawer"] {{
    position: fixed !important;
    bottom: 78px !important;
    right: 26px !important;
    width: min(490px, calc(100vw - 48px)) !important;
    max-height: calc(100vh - 108px) !important;
    z-index: 9998 !important;
    background-color: {p["bg_card"]} !important;
    background-image: {tick_css} !important;
    border: 1px solid {p["accent"]} !important;
    border-radius: 14px !important;
    padding: 0.85rem 1rem !important;
    box-shadow: 0 22px 60px rgba(0, 0, 0, {"0.65" if dark_mode else "0.22"}) !important;
}}

/* Vega/DataFrame Hover Element Toolbar (keep stroke-safe colors; no fill on path[fill=none]) */
[data-testid="stElementToolbar"] {{
    background-color: {p["bg_subtle"]} !important;
    border: 1px solid {p["border_color"]} !important;
    border-radius: 8px !important;
}}
[data-testid="stElementToolbarButton"],
[data-testid="stElementToolbarButtonIcon"],
[data-testid="stElementToolbar"] button,
[data-testid="stElementToolbar"] svg {{
    color: {p["text_primary"]} !important;
    background: transparent !important;
}}
[data-testid="stElementToolbar"] svg path:not([fill="none"]) {{
    fill: currentColor !important;
}}

/* Vega-Lite Hover Tooltip Portal */
#vg-tooltip-element.vg-tooltip {{
    background-color: {p["bg_card"]} !important;
    color: {p["text_primary"]} !important;
    border: 1px solid {p["border_solid"]} !important;
    border-radius: 8px !important;
    box-shadow: 0 8px 24px rgba(0, 0, 0, {"0.45" if dark_mode else "0.12"}) !important;
}}
#vg-tooltip-element.vg-tooltip table,
#vg-tooltip-element.vg-tooltip tr,
#vg-tooltip-element.vg-tooltip td {{
    background-color: transparent !important;
    color: {p["text_primary"]} !important;
}}
#vg-tooltip-element.vg-tooltip td.key {{
    color: {p["text_muted"]} !important;
}}

/* Main-area inputs, selects, buttons, and chat input */
[data-testid="stMain"] [data-baseweb="select"],
[data-testid="stMain"] [data-baseweb="select"] div,
[data-testid="stMain"] [data-baseweb="input"],
[data-testid="stMain"] [data-baseweb="input"] div,
[data-testid="stMain"] [data-baseweb="base-input"],
[data-testid="stMain"] [data-baseweb="base-input"] div,
[data-testid="stMain"] [data-testid="stDateInput"] > div,
[data-testid="stMain"] [data-testid="stDateInputField"],
[data-testid="stMain"] [data-testid="stMultiSelect"] > div,
[data-testid="stMain"] [data-testid="stSelectbox"] > div,
[data-testid="stMain"] [data-testid="stDateInput"] input,
[data-testid="stMain"] [data-testid="stDateInput"] span,
[data-testid="stMain"] input,
[data-testid="stMain"] textarea {{
    background-color: {p["bg_card"]} !important;
    color: {p["text_primary"]} !important;
    -webkit-text-fill-color: {p["text_primary"]} !important;
    border-color: {p["border_solid"]} !important;
}}
[data-testid="stMain"] input::placeholder,
[data-testid="stMain"] textarea::placeholder {{
    color: {p["text_muted"]} !important;
    -webkit-text-fill-color: {p["text_muted"]} !important;
    opacity: 1 !important;
}}
[data-testid="stMain"] [data-baseweb="select"] span,
[data-testid="stMain"] [data-baseweb="select"] div,
[data-testid="stMain"] [data-testid="stSelectboxIcon"],
[data-testid="stMain"] [data-testid="stSelectboxIcon"] svg,
[data-testid="stMain"] [data-testid="stDateInputCalendarButton"],
[data-testid="stMain"] [data-testid="stDateInputCalendarButton"] svg,
[data-testid="stMain"] [data-baseweb="select"] svg {{
    color: {p["text_primary"]} !important;
}}
[data-testid="stMain"] [data-baseweb="select"] svg path:not([fill="none"]),
[data-testid="stMain"] [data-testid="stSelectboxIcon"] svg path:not([fill="none"]),
[data-testid="stMain"] [data-testid="stDateInputCalendarButton"] svg path:not([fill="none"]) {{
    fill: {p["text_primary"]} !important;
}}

/* Popovers, Dropdown Menus & Streamlit 1.68 Floating Calendar Portal */
[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="menu"],
[data-baseweb="menu"] ul,
[data-testid="stSelectboxVirtualDropdown"],
[data-testid="stSelectboxVirtualDropdown"] div,
[role="listbox"],
#stFloatingOverlayPortal,
#stFloatingOverlayPortal > div,
[data-testid="stDateInputCalendar"],
[data-testid="stDateInputCalendar"] div,
[data-testid="stDateInputHeaderPickerPopover"],
[data-testid="stDateInputHeaderPickerPopover"] div,
[data-testid="stDateInputQuickSelectPopover"],
[data-testid="stDateInputQuickSelectPopover"] div {{
    background-color: {p["bg_card"]} !important;
    color: {p["text_primary"]} !important;
    border-color: {p["border_solid"]} !important;
}}
[data-testid="stDateInputCalendar"] button,
[data-testid="stDateInputCalendar"] span,
[data-testid="stDateInputCalendar"] p,
[data-testid="stDateInputHeaderPickerPopover"] button,
[data-testid="stDateInputQuickSelectPopover"] button {{
    color: {p["text_primary"]} !important;
    background-color: transparent !important;
}}
[data-testid="stDateInputCalendar"] button:hover {{
    background-color: {p["bg_subtle"]} !important;
    color: {p["accent"]} !important;
}}
[data-testid="stDateInputCalendar"] [aria-selected="true"],
[data-testid="stDateInputCalendar"] [aria-selected="true"] button {{
    background-color: {p["accent_soft"]} !important;
    color: {p["accent"]} !important;
}}
[data-testid="stDateInputCalendar"] svg {{
    color: {p["text_primary"]} !important;
}}
[data-baseweb="menu"] li,
[role="option"] {{
    background-color: {p["bg_card"]} !important;
    color: {p["text_primary"]} !important;
}}
[data-baseweb="menu"] li:hover,
[role="option"]:hover,
[role="option"][aria-selected="true"] {{
    background-color: {p["bg_subtle"]} !important;
    color: {p["accent"]} !important;
}}
[data-testid="stMain"] [data-baseweb="tag"],
[data-testid="stMain"] [data-baseweb="tag"] div,
[data-testid="stMain"] [data-baseweb="tag"] span {{
    background-color: {p["accent_soft"]} !important;
    color: {p["accent"]} !important;
    border-color: {p["border_color"]} !important;
}}
[data-testid="stAppViewContainer"] button[data-testid^="stBaseButton"],
[data-testid="stAppViewContainer"] .stButton > button,
[data-testid="stAppViewContainer"] .stDownloadButton > button {{
    background: {p["bg_card"]} !important;
    background-color: {p["bg_card"]} !important;
    color: {p["text_primary"]} !important;
    border: 1px solid {p["border_color"]} !important;
    border-radius: 8px;
    font-weight: 500;
    transition: all 160ms ease;
}}
[data-testid="stAppViewContainer"] button[data-testid^="stBaseButton"] *,
[data-testid="stAppViewContainer"] .stButton > button *,
[data-testid="stAppViewContainer"] .stDownloadButton > button * {{
    color: {p["text_primary"]} !important;
}}
[data-testid="stAppViewContainer"] button[data-testid^="stBaseButton"]:hover,
[data-testid="stAppViewContainer"] .stButton > button:hover,
[data-testid="stAppViewContainer"] .stDownloadButton > button:hover {{
    background: {p["bg_subtle"]} !important;
    background-color: {p["bg_subtle"]} !important;
    border-color: {p["accent"]} !important;
    color: {p["accent"]} !important;
}}
[data-testid="stAppViewContainer"] button[data-testid^="stBaseButton"]:hover *,
[data-testid="stAppViewContainer"] .stButton > button:hover *,
[data-testid="stAppViewContainer"] .stDownloadButton > button:hover * {{
    color: {p["accent"]} !important;
}}

/* Toggle switch & tooltip icon contrast */
[data-testid="stTooltipIcon"] svg,
[data-testid="stMain"] [data-testid="stTooltipIcon"] svg {{
    color: {p["text_muted"]} !important;
    stroke: {p["text_muted"]} !important;
}}
[data-testid="stMain"] [data-baseweb="checkbox"] > div:first-child {{
    background-color: {p["accent"] if dark_mode else "#7DA89F"} !important;
    border: 1px solid {p["border_solid"]} !important;
}}

/* Bottom chat input bar */
[data-testid="stBottom"],
[data-testid="stBottom"] > div {{
    background-color: {p["bg_main"]} !important;
}}
[data-testid="stChatInput"],
[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] > div > div {{
    background-color: {p["bg_card"]} !important;
    border-color: {p["border_solid"]} !important;
    border-radius: 10px;
}}
[data-testid="stChatInput"] button {{
    background-color: {p["accent_soft"]} !important;
    color: {p["accent"]} !important;
    border: 1px solid {p["border_color"]} !important;
}}
[data-testid="stChatInput"] button svg {{
    color: {p["accent"]} !important;
}}
[data-testid="stChatInput"] button svg path:not([fill="none"]) {{
    fill: {p["accent"]} !important;
}}
[data-testid="stChatInput"] textarea {{
    color: {p["text_primary"]} !important;
    background-color: {p["bg_card"]} !important;
}}
[data-testid="stChatInput"] textarea::placeholder {{
    color: {p["text_muted"]} !important;
    opacity: 1 !important;
}}

/* Cohesive Emerald HUD Sidebar (Dark & Light matched) */
[data-testid="stSidebar"] {{
    background-color: {p["bg_sidebar"]} !important;
    border-right: 1px solid {p["sidebar_border"]} !important;
}}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
    color: {p["sidebar_text"]} !important;
}}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
    color: {p["sidebar_muted"]} !important;
    font-weight: 600;
    letter-spacing: 0.08em;
    font-size: 0.70rem;
}}
[data-testid="stSidebar"] [role="radiogroup"] label {{
    padding: 0.48rem 0.7rem;
    border-radius: 8px;
    margin-bottom: 0.25rem;
    border: 1px solid transparent;
    transition: all 150ms ease;
}}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
    background: {p["sidebar_pill_bg"]} !important;
    border: 1px solid {p["border_color"]} !important;
    border-left: 3px solid {p["accent"]} !important;
}}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{
    color: {p["accent"]} !important;
    font-weight: 600;
}}
[data-testid="stSidebar"] [data-testid="stAlertContainer"],
[data-testid="stSidebar"] .stAlertContainer,
[data-testid="stSidebar"] [data-testid="stAlert"],
[data-testid="stSidebar"] [data-testid="stAlert"] > div,
[data-testid="stSidebar"] .stAlert,
[data-testid="stSidebar"] .stAlert > div {{
    background-color: {p["sidebar_alert_bg"]} !important;
    border: 1px solid {p["sidebar_border"]} !important;
    color: {p["sidebar_text"]} !important;
    border-radius: 8px;
}}
[data-testid="stSidebar"] .stAlert p,
[data-testid="stSidebar"] [data-testid="stAlertContainer"] *,
[data-testid="stSidebar"] [data-testid^="stAlertContent"] *,
[data-testid="stSidebar"] [data-testid="stAlert"] p {{
    color: {p["sidebar_text"]} !important;
}}
[data-testid="stSidebar"] button[data-testid^="stBaseButton"],
[data-testid="stSidebar"] .stButton > button {{
    background: {p["accent_soft"]} !important;
    background-color: {p["accent_soft"]} !important;
    border: 1px solid {p["border_color"]} !important;
    color: {p["sidebar_text"]} !important;
    border-radius: 8px;
    font-size: 0.83rem;
    font-weight: 500;
    transition: all 160ms ease;
    text-align: left;
}}
[data-testid="stSidebar"] button[data-testid^="stBaseButton"] *,
[data-testid="stSidebar"] .stButton > button * {{
    color: {p["sidebar_text"]} !important;
}}
[data-testid="stSidebar"] button[data-testid^="stBaseButton"]:hover,
[data-testid="stSidebar"] .stButton > button:hover {{
    background: {p["sidebar_pill_bg"]} !important;
    border-color: {p["accent"]} !important;
    color: {p["accent"]} !important;
    transform: translateY(-1px);
}}
[data-testid="stSidebar"] button[data-testid^="stBaseButton"]:hover *,
[data-testid="stSidebar"] .stButton > button:hover * {{
    color: {p["accent"]} !important;
}}

/* Top HUD Header Bar */
.zc-topbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.75rem;
    padding: 0.75rem 1.15rem;
    background: {p["glass_bg"]};
    backdrop-filter: blur(12px);
    border: 1px solid {p["border_color"]};
    background-image: {tick_css};
    border-radius: 10px;
    margin-bottom: 1rem;
    box-shadow: 0 2px 12px rgba(0, 0, 0, {"0.24" if dark_mode else "0.04"});
}}
.zc-brand-row {{
    display: flex;
    align-items: center;
    gap: 0.75rem;
}}
.zc-brand-hex {{
    width: 34px;
    height: 34px;
    border-radius: 8px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: {p["accent_soft"]};
    border: 1px solid {p["accent"]};
    color: {p["accent"]};
    font-weight: 700;
    font-size: 0.95rem;
    box-shadow: 0 0 12px {p["accent_soft"]};
}}
.zc-brand-title {{
    font-family: 'Space Grotesk', 'Inter', sans-serif;
    font-size: 1.08rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: {p["text_primary"]} !important;
}}
.zc-brand-accent {{
    color: {p["accent"]} !important;
    font-weight: 500;
}}
.zc-brand-sub {{
    font-size: 0.75rem;
    color: {p["text_muted"]} !important;
}}
.zc-pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 0.73rem;
    font-weight: 600;
    background: {p["bg_subtle"]};
    color: {p["text_primary"]} !important;
    border: 1px solid {p["border_color"]};
}}
.zc-dot-green {{
    width: 7px; height: 7px; border-radius: 50%;
    background: {p["accent"]}; display: inline-block;
    box-shadow: 0 0 6px {p["accent"]};
}}
.zc-dot-blue {{
    width: 7px; height: 7px; border-radius: 50%;
    background: {p["accent_secondary"]}; display: inline-block;
}}
.zc-dot-amber {{
    width: 7px; height: 7px; border-radius: 50%;
    background: #F59E0B; display: inline-block;
}}
.zc-dot-red {{
    width: 7px; height: 7px; border-radius: 50%;
    background: {p["warn"]}; display: inline-block;
}}

/* HUD Top Sparkline KPI Cards */
.zc-hud-kpi {{
    background: {p["bg_card_alpha"]};
    background-image: {tick_css};
    border: 1px solid {p["border_color"]};
    border-radius: 10px;
    padding: 0.9rem 1rem 0.65rem 1rem;
    height: 146px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: transform 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
    margin-bottom: 0.9rem;
}}
.zc-hud-kpi:hover {{
    transform: translateY(-2px);
    border-color: {p["accent"]};
    box-shadow: 0 6px 20px {p["accent_soft"]};
}}
.zc-hud-kpi-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.25rem;
}}
.zc-kpi-label {{
    font-size: 0.74rem;
    font-weight: 600;
    color: {p["text_muted"]} !important;
    letter-spacing: 0.02em;
}}
.zc-kpi-icon {{
    font-size: 0.75rem;
    color: {p["text_muted"]} !important;
    opacity: 0.8;
}}
.zc-hud-kpi-metric {{
    display: flex;
    align-items: baseline;
    gap: 0.5rem;
    flex-wrap: nowrap;
    overflow: hidden;
    margin-bottom: 0.35rem;
}}
.zc-kpi-value {{
    font-family: 'Space Grotesk', 'Inter', sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
    color: {p["text_primary"]} !important;
    line-height: 1.1;
    white-space: nowrap;
}}
.zc-kpi-delta {{
    font-size: 0.73rem;
    font-weight: 600;
    color: {p["accent"]} !important;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.zc-kpi-delta.warn {{
    color: {p["warn"]} !important;
}}
.zc-spark-wrap {{
    width: 100%;
    height: 52px;
    overflow: hidden;
}}

/* HUD Panel Header & Zone Rings */
.zc-panel-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    margin-bottom: 0.65rem;
}}
.zc-section-title {{
    font-family: 'Space Grotesk', 'Inter', sans-serif;
    font-size: 0.90rem;
    font-weight: 600;
    color: {p["text_primary"]} !important;
    letter-spacing: -0.01em;
    margin-bottom: 0;
}}
.zc-panel-pill {{
    font-size: 0.68rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 5px;
    background: {p["accent_soft"]};
    color: {p["accent"]} !important;
    border: 1px solid {p["border_color"]};
    white-space: nowrap;
    flex-shrink: 0;
}}
.zc-zone-row {{
    display: flex;
    align-items: center;
    gap: 1.75rem;
    flex-wrap: wrap;
    margin: 0.35rem 0 0.75rem 0;
}}
.zc-zone-item {{
    display: flex;
    align-items: center;
    gap: 0.75rem;
}}
.zc-zone-title {{
    font-size: 0.72rem;
    color: {p["text_muted"]} !important;
    font-weight: 500;
}}
.zc-zone-val {{
    font-family: 'Space Grotesk', 'Inter', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: {p["text_primary"]} !important;
    font-variant-numeric: tabular-nums;
    line-height: 1.2;
}}
.zc-zone-bar {{
    width: 110px;
    height: 4px;
    border-radius: 999px;
    background: {p["track_bg"]};
    margin-top: 4px;
    overflow: hidden;
}}

/* Skills-Achieved Style Payer Progress Bars */
.zc-skill-row {{
    margin-bottom: 0.9rem;
}}
.zc-skill-row:last-child {{
    margin-bottom: 0.2rem;
}}
.zc-skill-meta {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 0.3rem;
}}
.zc-skill-name {{
    font-size: 0.84rem;
    font-weight: 600;
    color: {p["text_primary"]} !important;
}}
.zc-skill-sub {{
    font-size: 0.72rem;
    color: {p["text_muted"]} !important;
    margin-left: 0.35rem;
}}
.zc-skill-pct {{
    font-family: 'Space Grotesk', 'Inter', sans-serif;
    font-size: 0.84rem;
    font-weight: 700;
    color: {p["text_primary"]} !important;
    font-variant-numeric: tabular-nums;
}}
.zc-skill-track {{
    position: relative;
    width: 100%;
    height: 6px;
    border-radius: 999px;
    background: {p["track_bg"]};
}}
.zc-skill-fill {{
    position: relative;
    height: 6px;
    border-radius: 999px;
    background: linear-gradient(90deg, {p["accent_secondary"]}, {p["accent"]});
    box-shadow: 0 0 8px {p["accent_soft"]};
}}
.zc-skill-knob {{
    position: absolute;
    right: -4px;
    top: -3px;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: {p["text_primary"]};
    border: 2px solid {p["accent"]};
    box-shadow: 0 0 8px {p["accent"]};
}}

/* Welcome Hero */
.zc-welcome-hero {{
    background: {p["bg_card_alpha"]};
    background-image: {tick_css};
    border: 1px solid {p["border_color"]};
    border-radius: 12px;
    padding: 1.35rem 1.6rem;
    margin-bottom: 1rem;
}}
.zc-welcome-title {{
    font-family: 'Space Grotesk', 'Inter', sans-serif;
    font-size: 1.2rem;
    font-weight: 700;
    color: {p["text_primary"]} !important;
    margin-bottom: 0.35rem;
    letter-spacing: -0.02em;
}}
.zc-welcome-sub {{
    font-size: 0.88rem;
    color: {p["text_muted"]} !important;
    margin-bottom: 0;
}}

/* Styled Data Tables */
.zc-table-wrap {{
    max-height: 390px;
    overflow: auto;
    background: {p["bg_card"]};
    border: 1px solid {p["border_color"]};
    border-radius: 10px;
    margin-bottom: 0.75rem;
}}
.zc-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.84rem;
    font-variant-numeric: tabular-nums;
    color: {p["text_primary"]};
}}
.zc-table thead th {{
    position: sticky;
    top: 0;
    background: {p["bg_subtle"]};
    color: {p["text_muted"]};
    font-weight: 600;
    text-align: left;
    padding: 0.6rem 0.85rem;
    border-bottom: 1px solid {p["border_solid"]};
    white-space: nowrap;
}}
.zc-table tbody td {{
    padding: 0.55rem 0.85rem;
    border-bottom: 1px solid {p["border_color"]};
    color: {p["text_primary"]};
    white-space: nowrap;
}}
.zc-table tbody tr:hover {{
    background: {p["bg_subtle"]};
}}

/* AI vs DB Distinction Badges */
.zc-badge-db {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 6px;
    font-size: 0.72rem;
    font-weight: 600;
    background: {p["accent_soft"]};
    color: {p["accent"]} !important;
    border: 1px solid {p["border_color"]};
    margin-bottom: 0.35rem;
}}
.zc-badge-ai {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 6px;
    font-size: 0.72rem;
    font-weight: 600;
    background: rgba(45, 212, 191, 0.14);
    color: {p["accent_secondary"]} !important;
    border: 1px solid {p["border_color"]};
    margin-bottom: 0.35rem;
}}

#MainMenu {{visibility: hidden;}}
footer {{visibility: hidden;}}
</style>""",
    )

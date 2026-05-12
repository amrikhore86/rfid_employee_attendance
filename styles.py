"""
styles.py — Visual Design System
==================================
All CSS lives here. Call `inject_styles()` once at app startup.

Design language: Industrial-minimal.
Palette: Deep slate backgrounds, electric cyan accent, warm amber warnings.
Typography: 'DM Mono' for data / monospace elements, 'Syne' for headings.
"""

import streamlit as st

# ── Design tokens ────────────────────────────────────────────────────────────

PALETTE = {
    "bg_base":      "#0D0F14",
    "bg_surface":   "#151820",
    "bg_elevated":  "#1C2030",
    "bg_hover":     "#222840",
    "accent":       "#00E5C8",      # electric cyan
    "accent_dim":   "#00B8A0",
    "accent_glow":  "rgba(0,229,200,0.15)",
    "amber":        "#F5A623",
    "red":          "#FF4D6A",
    "green":        "#2ECC8A",
    "text_primary": "#E8EAF0",
    "text_muted":   "#6B7399",
    "text_dim":     "#3D4468",
    "border":       "#252A3D",
    "border_accent":"rgba(0,229,200,0.35)",
}

FONTS = {
    "heading": "'Syne', sans-serif",
    "mono":    "'DM Mono', monospace",
    "body":    "'Syne', sans-serif",
}

# ── CSS template ─────────────────────────────────────────────────────────────

_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@400;500&display=swap');

/* ── Reset & base ───────────────────────────────────────────────────────── */
*, *::before, *::after {{ box-sizing: border-box; }}

html, .stApp {{
    background-color: {bg_base} !important;
    color: {text_primary};
    font-family: {font_body};
}}

/* ── Hide Streamlit chrome ──────────────────────────────────────────────── */
#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{
    padding: 2rem 2.5rem 4rem !important;
    max-width: 1400px;
}}

/* ── Sidebar ────────────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {{
    background: {bg_surface} !important;
    border-right: 1px solid {border} !important;
}}

section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span {{
    color: {text_muted} !important;
    font-family: {font_mono};
    font-size: 0.75rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}}

/* Sidebar logo / brand */
.sidebar-brand {{
    padding: 1.5rem 1rem 2rem;
    border-bottom: 1px solid {border};
    margin-bottom: 1.5rem;
}}
.sidebar-brand h1 {{
    font-family: {font_heading};
    font-size: 1.5rem;
    font-weight: 800;
    color: {accent};
    letter-spacing: -0.02em;
    margin: 0;
}}
.sidebar-brand span {{
    font-family: {font_mono} !important;
    font-size: 0.65rem !important;
    color: {text_dim} !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
}}

/* ── Page headings ──────────────────────────────────────────────────────── */
h1, h2, h3 {{
    font-family: {font_heading} !important;
    font-weight: 700 !important;
    color: {text_primary} !important;
    letter-spacing: -0.02em;
}}

h1 {{ font-size: 2rem !important; font-weight: 800 !important; }}
h2 {{ font-size: 1.25rem !important; }}
h3 {{ font-size: 1rem !important; color: {text_muted} !important; font-weight: 600 !important; }}

/* Section label */
.section-label {{
    font-family: {font_mono};
    font-size: 0.68rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: {accent};
    margin-bottom: 0.75rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}}
.section-label::after {{
    content: '';
    flex: 1;
    height: 1px;
    background: {border};
}}

/* ── Stat cards ─────────────────────────────────────────────────────────── */
.stat-card {{
    background: {bg_surface};
    border: 1px solid {border};
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s, transform 0.2s;
}}
.stat-card:hover {{
    border-color: {border_accent};
    transform: translateY(-2px);
}}
.stat-card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, {accent}, transparent);
    opacity: 0.6;
}}
.stat-card .label {{
    font-family: {font_mono};
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: {text_muted};
    margin-bottom: 0.5rem;
}}
.stat-card .value {{
    font-family: {font_heading};
    font-size: 2.25rem;
    font-weight: 800;
    color: {text_primary};
    line-height: 1;
}}
.stat-card .sub {{
    font-family: {font_mono};
    font-size: 0.7rem;
    color: {text_dim};
    margin-top: 0.4rem;
}}
.stat-card.accent .value {{ color: {accent}; }}
.stat-card.amber  .value {{ color: {amber}; }}
.stat-card.red    .value {{ color: {red}; }}
.stat-card.green  .value {{ color: {green}; }}

/* ── Data tables ─────────────────────────────────────────────────────────── */
.stDataFrame {{
    border: 1px solid {border} !important;
    border-radius: 10px !important;
    overflow: hidden;
}}

.stDataFrame thead th {{
    background: {bg_elevated} !important;
    color: {text_muted} !important;
    font-family: {font_mono} !important;
    font-size: 0.68rem !important;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 0.75rem 1rem !important;
    border-bottom: 1px solid {border} !important;
}}

.stDataFrame tbody tr {{
    transition: background 0.15s;
}}
.stDataFrame tbody tr:hover td {{
    background: {bg_hover} !important;
}}
.stDataFrame tbody td {{
    font-family: {font_mono} !important;
    font-size: 0.8rem !important;
    color: {text_primary} !important;
    border-bottom: 1px solid {border} !important;
    padding: 0.65rem 1rem !important;
    background: {bg_surface} !important;
}}

/* ── Buttons ────────────────────────────────────────────────────────────── */
.stButton > button {{
    background: transparent !important;
    border: 1px solid {accent} !important;
    color: {accent} !important;
    font-family: {font_mono} !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    border-radius: 6px !important;
    padding: 0.55rem 1.25rem !important;
    transition: background 0.2s, box-shadow 0.2s, transform 0.15s !important;
}}
.stButton > button:hover {{
    background: {accent_glow} !important;
    box-shadow: 0 0 20px {accent_glow} !important;
    transform: translateY(-1px) !important;
}}
.stButton > button:active {{
    transform: translateY(0) !important;
}}

/* Primary button variant */
.btn-primary .stButton > button {{
    background: {accent} !important;
    color: {bg_base} !important;
    font-weight: 600 !important;
}}
.btn-primary .stButton > button:hover {{
    background: {accent_dim} !important;
    box-shadow: 0 0 24px {accent_glow} !important;
}}

/* Danger variant */
.btn-danger .stButton > button {{
    border-color: {red} !important;
    color: {red} !important;
}}
.btn-danger .stButton > button:hover {{
    background: rgba(255,77,106,0.12) !important;
}}

/* ── Form inputs ─────────────────────────────────────────────────────────── */
.stTextInput input, .stSelectbox select {{
    background: {bg_elevated} !important;
    border: 1px solid {border} !important;
    border-radius: 6px !important;
    color: {text_primary} !important;
    font-family: {font_mono} !important;
    font-size: 0.85rem !important;
    padding: 0.6rem 0.9rem !important;
    transition: border-color 0.2s, box-shadow 0.2s;
}}
.stTextInput input:focus {{
    border-color: {accent} !important;
    box-shadow: 0 0 0 3px {accent_glow} !important;
    outline: none !important;
}}

.stTextInput label, .stSelectbox label {{
    font-family: {font_mono} !important;
    font-size: 0.68rem !important;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: {text_muted} !important;
}}

/* ── Alerts / Notifications ──────────────────────────────────────────────── */
.stAlert {{
    border-radius: 8px !important;
    border: none !important;
    font-family: {font_mono} !important;
    font-size: 0.8rem !important;
}}

/* ── Status badges ───────────────────────────────────────────────────────── */
.badge {{
    display: inline-block;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    font-family: {font_mono};
    font-size: 0.65rem;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}}
.badge-active  {{ background: rgba(46,204,138,0.15); color: {green}; border: 1px solid rgba(46,204,138,0.3); }}
.badge-blocked {{ background: rgba(255,77,106,0.15); color: {red};   border: 1px solid rgba(255,77,106,0.3); }}

/* ── Panel / card wrappers ───────────────────────────────────────────────── */
.panel {{
    background: {bg_surface};
    border: 1px solid {border};
    border-radius: 12px;
    padding: 1.5rem;
}}

/* ── UID chip ────────────────────────────────────────────────────────────── */
.uid-chip {{
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: {bg_elevated};
    border: 1px solid {border_accent};
    border-radius: 6px;
    padding: 0.6rem 1rem;
    font-family: {font_mono};
    font-size: 1rem;
    color: {accent};
    letter-spacing: 0.12em;
    font-weight: 500;
}}

/* ── Divider ─────────────────────────────────────────────────────────────── */
hr {{
    border: none !important;
    border-top: 1px solid {border} !important;
    margin: 2rem 0 !important;
}}

/* ── Scrollbar ───────────────────────────────────────────────────────────── */
::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: {bg_base}; }}
::-webkit-scrollbar-thumb {{ background: {border}; border-radius: 3px; }}
::-webkit-scrollbar-thumb:hover {{ background: {text_dim}; }}
"""


# ── Public API ────────────────────────────────────────────────────────────────

def inject_styles() -> None:
    """Inject the full CSS design system into the Streamlit app."""
    css = _CSS.format(
        bg_base      = PALETTE["bg_base"],
        bg_surface   = PALETTE["bg_surface"],
        bg_elevated  = PALETTE["bg_elevated"],
        bg_hover     = PALETTE["bg_hover"],
        accent       = PALETTE["accent"],
        accent_dim   = PALETTE["accent_dim"],
        accent_glow  = PALETTE["accent_glow"],
        amber        = PALETTE["amber"],
        red          = PALETTE["red"],
        green        = PALETTE["green"],
        text_primary = PALETTE["text_primary"],
        text_muted   = PALETTE["text_muted"],
        text_dim     = PALETTE["text_dim"],
        border       = PALETTE["border"],
        border_accent= PALETTE["border_accent"],
        font_heading = FONTS["heading"],
        font_mono    = FONTS["mono"],
        font_body    = FONTS["body"],
    )
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def stat_card(label: str, value: str | int, sub: str = "", variant: str = "") -> str:
    """Return the HTML for a stat card."""
    cls = f"stat-card {variant}".strip()
    return f"""
    <div class="{cls}">
        <div class="label">{label}</div>
        <div class="value">{value}</div>
        {"<div class='sub'>" + sub + "</div>" if sub else ""}
    </div>
    """


def section_label(text: str) -> None:
    """Render a styled section label."""
    st.markdown(f'<div class="section-label">{text}</div>', unsafe_allow_html=True)


def uid_chip(uid: str) -> None:
    """Render a highlighted UID badge."""
    st.markdown(
        f'<div class="uid-chip">⬡ &nbsp;{uid}</div>',
        unsafe_allow_html=True,
    )


def status_badge(status: str) -> str:
    """Return an HTML status badge."""
    variant = "active" if status == "Active" else "blocked"
    return f'<span class="badge badge-{variant}">{status}</span>'

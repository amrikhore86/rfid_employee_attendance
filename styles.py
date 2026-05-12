"""
styles.py — Visual Design System
==================================
All CSS lives here. Call inject_styles() once at app startup.

Design language  : Industrial-minimal dark.
Accent           : Electric cyan  #00E5C8
Warning / Unknown: Amber          #F5A623
Danger           : Red            #FF4D6A
Success          : Green          #2ECC8A
Typography       : Syne (headings) + DM Mono (data / mono)
"""

import streamlit as st

# ── Design tokens ─────────────────────────────────────────────────────────────
PALETTE: dict[str, str] = {
    "bg_base":       "#0D0F14",
    "bg_surface":    "#151820",
    "bg_elevated":   "#1C2030",
    "bg_hover":      "#222840",
    "accent":        "#00E5C8",
    "accent_dim":    "#00B8A0",
    "accent_glow":   "rgba(0,229,200,0.15)",
    "amber":         "#F5A623",
    "amber_glow":    "rgba(245,166,35,0.12)",
    "red":           "#FF4D6A",
    "red_glow":      "rgba(255,77,106,0.12)",
    "green":         "#2ECC8A",
    "green_glow":    "rgba(46,204,138,0.12)",
    "text_primary":  "#E8EAF0",
    "text_muted":    "#6B7399",
    "text_dim":      "#3D4468",
    "border":        "#252A3D",
    "border_accent": "rgba(0,229,200,0.30)",
}

# ── CSS ───────────────────────────────────────────────────────────────────────
_CSS_TEMPLATE = """
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:ital,wght@0,400;0,500;1,400&display=swap');

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

html, .stApp {{
    background-color: {bg_base} !important;
    color: {text_primary};
    font-family: 'Syne', sans-serif;
}}

/* ── Hide Streamlit chrome ─────────────────────────────────────────────── */
#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{
    padding: 2rem 2.5rem 4rem !important;
    max-width: 1400px;
}}

/* ── Sidebar ───────────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {{
    background: {bg_surface} !important;
    border-right: 1px solid {border} !important;
}}
section[data-testid="stSidebar"] * {{
    font-family: 'DM Mono', monospace !important;
}}

.sidebar-brand {{
    padding: 1.75rem 1.25rem 1.5rem;
    border-bottom: 1px solid {border};
    margin-bottom: 1.5rem;
}}
.sidebar-brand .brand-name {{
    font-family: 'Syne', sans-serif !important;
    font-size: 1.4rem;
    font-weight: 800;
    color: {accent};
    letter-spacing: -0.02em;
    display: block;
}}
.sidebar-brand .brand-sub {{
    font-size: 0.65rem;
    color: {text_dim};
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-top: 0.3rem;
    display: block;
}}

/* ── Typography ────────────────────────────────────────────────────────── */
h1, h2, h3 {{
    font-family: 'Syne', sans-serif !important;
    color: {text_primary} !important;
    letter-spacing: -0.025em;
}}
h1 {{ font-size: 1.75rem !important; font-weight: 800 !important; }}
h2 {{ font-size: 1.2rem  !important; font-weight: 700 !important; }}

.page-subtitle {{
    font-family: 'DM Mono', monospace;
    font-size: 0.78rem;
    color: {text_muted};
    margin-top: -0.5rem;
    margin-bottom: 1.75rem;
    letter-spacing: 0.02em;
}}

.section-label {{
    display: flex;
    align-items: center;
    gap: 0.6rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: {accent};
    margin-bottom: 0.9rem;
}}
.section-label::after {{
    content: '';
    flex: 1;
    height: 1px;
    background: {border};
}}

/* ── Stat cards ────────────────────────────────────────────────────────── */
.stat-card {{
    background: {bg_surface};
    border: 1px solid {border};
    border-radius: 12px;
    padding: 1.1rem 1.35rem 1.25rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s, transform 0.2s;
}}
.stat-card:hover {{ border-color: {border_accent}; transform: translateY(-2px); }}
.stat-card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
}}
.stat-card.c-accent::before {{ background: linear-gradient(90deg,{accent},transparent); }}
.stat-card.c-green::before  {{ background: linear-gradient(90deg,{green},transparent); }}
.stat-card.c-red::before    {{ background: linear-gradient(90deg,{red},transparent); }}
.stat-card.c-amber::before  {{ background: linear-gradient(90deg,{amber},transparent); }}

.stat-card .sc-label {{
    font-family: 'DM Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    color: {text_muted};
    margin-bottom: 0.45rem;
}}
.stat-card .sc-value {{
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    line-height: 1;
}}
.stat-card.c-accent .sc-value {{ color: {accent}; }}
.stat-card.c-green  .sc-value {{ color: {green};  }}
.stat-card.c-red    .sc-value {{ color: {red};    }}
.stat-card.c-amber  .sc-value {{ color: {amber};  }}
.stat-card .sc-sub {{
    font-family: 'DM Mono', monospace;
    font-size: 0.67rem;
    color: {text_dim};
    margin-top: 0.35rem;
}}

/* ── Tables ────────────────────────────────────────────────────────────── */
.stDataFrame {{
    border: 1px solid {border} !important;
    border-radius: 10px !important;
    overflow: hidden;
}}
.stDataFrame thead th {{
    background: {bg_elevated} !important;
    color: {text_muted} !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.65rem !important;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 0.7rem 1rem !important;
    border-bottom: 1px solid {border} !important;
}}
.stDataFrame tbody td {{
    font-family: 'DM Mono', monospace !important;
    font-size: 0.78rem !important;
    color: {text_primary} !important;
    border-bottom: 1px solid {border} !important;
    padding: 0.6rem 1rem !important;
    background: {bg_surface} !important;
}}
.stDataFrame tbody tr:hover td {{ background: {bg_hover} !important; }}

/* ── Buttons ───────────────────────────────────────────────────────────── */
.stButton > button {{
    background: transparent !important;
    border: 1px solid {accent} !important;
    color: {accent} !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    border-radius: 6px !important;
    padding: 0.5rem 1.1rem !important;
    transition: background 0.2s, box-shadow 0.2s, transform 0.15s !important;
    width: 100%;
}}
.stButton > button:hover {{
    background: {accent_glow} !important;
    box-shadow: 0 0 18px {accent_glow} !important;
    transform: translateY(-1px) !important;
}}
.btn-primary .stButton > button {{
    background: {accent} !important;
    color: {bg_base} !important;
    font-weight: 600 !important;
}}
.btn-primary .stButton > button:hover {{
    background: {accent_dim} !important;
    box-shadow: 0 0 22px {accent_glow} !important;
}}
.btn-danger .stButton > button {{
    border-color: {red} !important;
    color: {red} !important;
}}
.btn-danger .stButton > button:hover {{
    background: {red_glow} !important;
    box-shadow: none !important;
}}
.btn-warn .stButton > button {{
    border-color: {amber} !important;
    color: {amber} !important;
}}
.btn-warn .stButton > button:hover {{
    background: {amber_glow} !important;
    box-shadow: none !important;
}}

/* ── Inputs ────────────────────────────────────────────────────────────── */
.stTextInput input, .stSelectbox > div > div {{
    background: {bg_elevated} !important;
    border: 1px solid {border} !important;
    border-radius: 6px !important;
    color: {text_primary} !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.82rem !important;
}}
.stTextInput input:focus {{
    border-color: {accent} !important;
    box-shadow: 0 0 0 3px {accent_glow} !important;
}}
.stTextInput label, .stSelectbox label {{
    font-family: 'DM Mono', monospace !important;
    font-size: 0.65rem !important;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: {text_muted} !important;
}}

/* ── Streamlit alerts ──────────────────────────────────────────────────── */
.stAlert {{
    border-radius: 8px !important;
    border-left-width: 3px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.78rem !important;
}}

/* ── Badges ────────────────────────────────────────────────────────────── */
.badge {{
    display: inline-block;
    padding: 0.18rem 0.6rem;
    border-radius: 999px;
    font-family: 'DM Mono', monospace;
    font-size: 0.62rem;
    font-weight: 500;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    white-space: nowrap;
}}
.badge-active  {{ background:{green_glow};  color:{green};  border:1px solid rgba(46,204,138,0.3); }}
.badge-blocked {{ background:{red_glow};    color:{red};    border:1px solid rgba(255,77,106,0.3); }}
.badge-unknown {{ background:{amber_glow};  color:{amber};  border:1px solid rgba(245,166,35,0.3); }}
.badge-access  {{ background:{accent_glow}; color:{accent}; border:1px solid {border_accent}; }}

/* ── Employee card ─────────────────────────────────────────────────────── */
.emp-card {{
    background: {bg_elevated};
    border: 1px solid {border};
    border-radius: 10px;
    padding: 1rem 1.25rem;
    margin: 0.6rem 0 1rem;
}}
.emp-card .dept-label {{
    font-family: 'DM Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: {text_muted};
    margin-bottom: 0.35rem;
}}
.emp-card .emp-name {{
    font-family: 'Syne', sans-serif;
    font-size: 1.05rem;
    font-weight: 700;
    color: {text_primary};
    margin-bottom: 0.45rem;
}}
.emp-card .uid-tag {{
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    color: {text_muted};
    margin-right: 0.6rem;
}}

/* ── New-card alert banner ─────────────────────────────────────────────── */
.new-card-banner {{
    background: {amber_glow};
    border: 1px solid rgba(245,166,35,0.35);
    border-radius: 10px;
    padding: 1rem 1.5rem;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    gap: 1rem;
}}
.new-card-banner .banner-icon {{ font-size: 1.3rem; }}
.new-card-banner .banner-label {{
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: {amber};
    margin-bottom: 0.25rem;
}}
.new-card-banner .banner-uid {{
    font-family: 'DM Mono', monospace;
    font-size: 0.95rem;
    color: {text_primary};
    letter-spacing: 0.14em;
}}

/* ── Employee row ──────────────────────────────────────────────────────── */
.emp-row-sep {{
    height: 1px;
    background: {border};
    margin: 0.15rem 0 0.55rem;
}}

/* ── Scrollbar ─────────────────────────────────────────────────────────── */
::-webkit-scrollbar {{ width: 5px; height: 5px; }}
::-webkit-scrollbar-track {{ background: {bg_base}; }}
::-webkit-scrollbar-thumb {{ background: {border}; border-radius: 3px; }}
::-webkit-scrollbar-thumb:hover {{ background: {text_dim}; }}

hr {{ border: none !important; border-top: 1px solid {border} !important; margin: 1.75rem 0 !important; }}
"""


def inject_styles() -> None:
    """Inject the full CSS design system into the Streamlit app."""
    css = _CSS_TEMPLATE.format(**PALETTE)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


# ── HTML helper components ────────────────────────────────────────────────────

def stat_card(label: str, value: str | int, sub: str = "", colour: str = "accent") -> str:
    """Return the HTML string for a KPI stat card."""
    sub_html = f'<div class="sc-sub">{sub}</div>' if sub else ""
    return (
        f'<div class="stat-card c-{colour}">'
        f'  <div class="sc-label">{label}</div>'
        f'  <div class="sc-value">{value}</div>'
        f'  {sub_html}'
        f'</div>'
    )


def section_label(text: str) -> None:
    """Render a styled section label with a trailing rule."""
    st.markdown(f'<div class="section-label">{text}</div>', unsafe_allow_html=True)


def status_badge(status: str) -> str:
    """Return the HTML string for an employee status badge."""
    variant = {
        "Active":  "active",
        "Blocked": "blocked",
        "Unknown": "unknown",
    }.get(status, "unknown")
    return f'<span class="badge badge-{variant}">{status}</span>'


def event_badge(event_type: str) -> str:
    """Return the HTML string for an event-type badge."""
    labels = {
        "access":  ("Access Granted", "access"),
        "blocked": ("Blocked",        "blocked"),
        "unknown": ("Unknown Card",   "unknown"),
    }
    label, variant = labels.get(event_type, ("Unknown", "unknown"))
    return f'<span class="badge badge-{variant}">{label}</span>'

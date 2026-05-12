"""
app.py — Application Entry Point
==================================
Bootstraps the Streamlit app: page config, CSS injection,
DB initialisation, and top-level page routing.

Run with:
    streamlit run app.py
"""

import streamlit as st

from database import AccessDB
from styles import inject_styles
from ui_components import render_monitoring_portal, render_admin_dashboard, render_sidebar

# ── Page configuration (must be the first Streamlit call) ────────────────────
st.set_page_config(
    page_title="Employee Logging",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject design system ──────────────────────────────────────────────────────
inject_styles()


# ── Shared, session-scoped database handle ────────────────────────────────────
@st.cache_resource
def get_db() -> AccessDB:
    """
    Initialise the database once per server session.
    st.cache_resource ensures this runs only on first load,
    not on every Streamlit rerun.
    """
    db = AccessDB()
    db.initialise()
    return db


db = get_db()

# ── Navigation & routing ──────────────────────────────────────────────────────
page = render_sidebar()

if page == "Monitoring Portal":
    render_monitoring_portal(db)
elif page == "Admin Dashboard":
    render_admin_dashboard(db)

"""
Access Management System — Main Application
============================================
Entry point for the Streamlit dashboard.
Handles page routing, session state initialisation,
and delegates rendering to ui_components.
"""

import os
import streamlit as st

from database import AccessDB
from styles import inject_styles
from ui_components import (
    render_monitoring_portal,
    render_admin_dashboard,
    render_sidebar,
)

# ── Page config (must be the very first Streamlit call) ─────────────────────
st.set_page_config(
    page_title="AccessOS",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject custom CSS theme ──────────────────────────────────────────────────
inject_styles()

# ── Shared DB instance (cached for the session) ─────────────────────────────
@st.cache_resource
def get_db() -> AccessDB:
    """Return a single, session-scoped database handle."""
    db = AccessDB()
    db.initialise()
    return db


db = get_db()

# ── Navigation ───────────────────────────────────────────────────────────────
page = render_sidebar()

if page == "Monitoring Portal":
    render_monitoring_portal(db)
elif page == "Admin Dashboard":
    render_admin_dashboard(db)

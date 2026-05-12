"""
ui_components.py — Reusable UI Components
==========================================
Each function renders a self-contained section of the dashboard.
Components receive a database handle (AccessDB) and call Streamlit
directly; no SQL or business logic lives here.
"""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st

from database import AccessDB, Employee
from styles import (
    PALETTE,
    section_label,
    stat_card,
    status_badge,
    uid_chip,
)

# ── Constants ────────────────────────────────────────────────────────────────
LAST_SCAN_FILE = "last_scan.txt"


# ── Sidebar ──────────────────────────────────────────────────────────────────

def render_sidebar() -> str:
    """
    Render sidebar navigation and branding.

    Returns
    -------
    str: The selected page name.
    """
    with st.sidebar:
        # Brand
        st.markdown(
            """
            <div class="sidebar-brand">
                <h1>AccessOS</h1>
                <span>v2.0 · RFID Management</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        page = st.selectbox(
            "NAVIGATE",
            options=["Monitoring Portal", "Admin Dashboard"],
            label_visibility="visible",
        )

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div style="font-family: 'DM Mono', monospace; font-size: 0.65rem;
                        color: {PALETTE['text_dim']}; padding: 0 0.5rem;
                        line-height: 1.8;">
                <div>● DB · system.db</div>
                <div>● Port · COM7</div>
                <div>● Baud · 9600</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return page


# ── Monitoring Portal ────────────────────────────────────────────────────────

def render_monitoring_portal(db: AccessDB) -> None:
    """Render the live attendance monitoring page."""

    # ── Page header
    muted = PALETTE["text_muted"]
    st.markdown("# Monitoring Portal")
    st.markdown(
        f"<p style='font-family: DM Mono, monospace; font-size: 0.8rem; "
        f"color: {muted}; margin-top: -0.75rem; margin-bottom: 1.5rem;'>"
        f"Real-time access event log</p>",
        unsafe_allow_html=True,
    )

    # ── Headline stats
    stats = db.get_stats()
    cols = st.columns(4)
    cards = [
        ("Total Employees", stats["total_employees"], "",               "accent"),
        ("Active",          stats["active_employees"], "authorised",    "green"),
        ("Blocked",         stats["blocked_employees"], "unauthorised", "red"),
        ("Today's Scans",   stats["today_scans"],      "access events", "amber"),
    ]
    for col, (label, value, sub, variant) in zip(cols, cards):
        with col:
            st.markdown(stat_card(label, value, sub, variant), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Two-column layout
    left, right = st.columns([3, 2], gap="large")

    with left:
        section_label("Live Access Feed")

        logs_df = db.get_logs(limit=200)

        if logs_df.empty:
            st.info("No access events recorded yet.")
        else:
            # Add status badges (rendered as plain text in dataframe)
            display_df = logs_df[["Time", "Name", "Department", "UID"]].copy()
            st.dataframe(
                display_df,
                use_container_width=True,
                height=420,
                hide_index=True,
            )

        c1, c2 = st.columns([1, 5])
        with c1:
            if st.button("⟳  Refresh", key="refresh_feed"):
                st.rerun()

    with right:
        section_label("Employee History")

        employees = db.get_employees()

        if employees.empty:
            st.info("No employees registered.")
        else:
            selected_name = st.selectbox(
                "Select Employee",
                options=employees["name"].tolist(),
                key="emp_history_select",
            )

            uid = employees.loc[
                employees["name"] == selected_name, "uid"
            ].values[0]

            dept = employees.loc[
                employees["name"] == selected_name, "department"
            ].values[0]

            status = employees.loc[
                employees["name"] == selected_name, "status"
            ].values[0]

            # Employee mini-card
            st.markdown(
                f"""
                <div style="background:{PALETTE['bg_elevated']}; border:1px solid
                     {PALETTE['border']}; border-radius:10px; padding:1rem 1.25rem;
                     margin: 0.75rem 0 1rem;">
                    <div style="font-family:'DM Mono',monospace; font-size:0.65rem;
                                color:{PALETTE['text_muted']}; text-transform:uppercase;
                                letter-spacing:0.1em; margin-bottom:0.5rem;">
                        {dept}
                    </div>
                    <div style="font-family:'Syne',sans-serif; font-size:1.1rem;
                                font-weight:700; color:{PALETTE['text_primary']};
                                margin-bottom:0.5rem;">
                        {selected_name}
                    </div>
                    <div style="display:flex; align-items:center; gap:0.75rem;">
                        <span style="font-family:'DM Mono',monospace; font-size:0.72rem;
                                     color:{PALETTE['text_muted']};">{uid}</span>
                        {status_badge(status)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            history = db.get_logs(uid=uid, limit=10)[["Time"]]

            if history.empty:
                st.caption("No access history for this employee.")
            else:
                st.dataframe(
                    history,
                    use_container_width=True,
                    hide_index=True,
                    height=min(380, 38 + len(history) * 38),
                )


# ── Admin Dashboard ──────────────────────────────────────────────────────────

def render_admin_dashboard(db: AccessDB) -> None:
    """Render the admin control panel."""

    muted = PALETTE["text_muted"]
    st.markdown("# Admin Dashboard")
    st.markdown(
        f"<p style='font-family: DM Mono, monospace; font-size: 0.8rem; "
        f"color: {muted}; margin-top: -0.75rem; margin-bottom: 1.5rem;'>"
        f"Employee registration & access control</p>",
        unsafe_allow_html=True,
    )

    # ── New card banner (if a scan is pending)
    _render_registration_form(db)

    st.markdown("<hr>", unsafe_allow_html=True)

    # ── Employee table + management
    _render_employee_management(db)


def _render_registration_form(db: AccessDB) -> None:
    """Show a registration form if a new unregistered card was scanned."""

    if not os.path.exists(LAST_SCAN_FILE):
        st.info(
            "⬡  No new card detected. Tap an unregistered card on the reader "
            "to begin registration.",
            icon=None,
        )
        return

    with open(LAST_SCAN_FILE, "r") as fh:
        pending_uid = fh.read().strip()

    # Alert banner
    st.markdown(
        f"""
        <div style="background: rgba(245,166,35,0.1); border: 1px solid
             rgba(245,166,35,0.35); border-radius: 10px; padding: 1rem 1.5rem;
             margin-bottom: 1.5rem; display:flex; align-items:center; gap:1rem;">
            <span style="font-size:1.25rem;">⚠</span>
            <div>
                <div style="font-family:'DM Mono',monospace; font-size:0.68rem;
                            letter-spacing:0.1em; text-transform:uppercase;
                            color:{PALETTE['amber']}; margin-bottom:0.25rem;">
                    New Unregistered Card Detected
                </div>
                <div style="font-family:'DM Mono',monospace; font-size:1rem;
                            color:{PALETTE['text_primary']}; letter-spacing:0.15em;">
                    {pending_uid}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    section_label("Register New Employee")

    with st.form("registration_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name", placeholder="e.g. Priya Sharma")
        with col2:
            dept = st.text_input("Department", placeholder="e.g. Engineering")

        submitted = st.form_submit_button("Register & Activate Card")

    if submitted:
        if not name.strip() or not dept.strip():
            st.error("Both Name and Department are required.")
            return

        db.upsert_employee(Employee(
            uid=pending_uid,
            name=name.strip(),
            department=dept.strip(),
            status="Active",
        ))

        if os.path.exists(LAST_SCAN_FILE):
            os.remove(LAST_SCAN_FILE)

        st.success(f"✓ {name.strip()} registered and activated successfully.")
        st.rerun()


def _render_employee_management(db: AccessDB) -> None:
    """Render the employee directory with inline status controls."""

    section_label("Employee Directory")

    employees = db.get_employees()

    if employees.empty:
        st.info("No employees in the database.")
        return

    # ── Summary row
    total   = len(employees)
    active  = (employees["status"] == "Active").sum()
    blocked = total - active

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            stat_card("Total", total, "registered", "accent"),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            stat_card("Active", active, "authorised", "green"),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            stat_card("Blocked", blocked, "unauthorised", "red"),
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Employee rows
    for _, row in employees.iterrows():
        _render_employee_row(db, row)


def _render_employee_row(db: AccessDB, row: pd.Series) -> None:
    """Render a single employee management row."""

    uid    = row["uid"]
    name   = row["name"]
    dept   = row["department"]
    status = row["status"]

    is_active = status == "Active"

    with st.container():
        col_info, col_badge, col_toggle, col_delete = st.columns(
            [4, 1.2, 1.5, 1], gap="small"
        )

        with col_info:
            st.markdown(
                f"""
                <div style="padding: 0.6rem 0;">
                    <div style="font-family:'Syne',sans-serif; font-weight:600;
                                color:{PALETTE['text_primary']}; font-size:0.92rem;">
                        {name}
                    </div>
                    <div style="font-family:'DM Mono',monospace; font-size:0.7rem;
                                color:{PALETTE['text_muted']}; margin-top:0.2rem;">
                        {dept} &nbsp;·&nbsp; {uid}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_badge:
            st.markdown(
                f"<div style='padding:0.75rem 0;'>{status_badge(status)}</div>",
                unsafe_allow_html=True,
            )

        with col_toggle:
            new_status = "Blocked" if is_active else "Active"
            btn_label  = "Block Access" if is_active else "Grant Access"
            btn_style  = "btn-danger" if is_active else "btn-primary"

            st.markdown(f"<div class='{btn_style}'>", unsafe_allow_html=True)
            if st.button(btn_label, key=f"toggle_{uid}"):
                db.set_employee_status(uid, new_status)
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        with col_delete:
            st.markdown("<div class='btn-danger'>", unsafe_allow_html=True)
            if st.button("Delete", key=f"delete_{uid}"):
                db.delete_employee(uid)
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        # Thin separator
        border = PALETTE["border"]
        st.markdown(
            f"<div style='height:1px; background:{border}; "
            f"margin: 0.1rem 0 0.5rem;'></div>",
            unsafe_allow_html=True,
        )

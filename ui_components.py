"""
ui_components.py — UI Components
==================================
Each function renders a self-contained page section.
No SQL or business logic lives here — all DB access goes
through the AccessDB interface in database.py.

Auto-refresh
------------
The monitoring portal polls `db.get_latest_log_id()` every
POLL_INTERVAL_MS milliseconds via st_autorefresh. If the ID
has changed since the last render, the page reruns automatically.

Employee selection fix
----------------------
The selectbox key is stable (not reset on rerun) because we
store the chosen index in st.session_state rather than the name.
This prevents the widget jumping back to the top after a rerun.
"""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st

try:
    from streamlit_autorefresh import st_autorefresh   # pip install streamlit-autorefresh
    _HAS_AUTOREFRESH = True
except ImportError:
    _HAS_AUTOREFRESH = False

from database import AccessDB, Employee, EVENT_UNKNOWN
from styles import (
    PALETTE,
    event_badge,
    section_label,
    stat_card,
    status_badge,
)

# ── Constants ─────────────────────────────────────────────────────────────────
LAST_SCAN_FILE    = "last_scan.txt"
POLL_INTERVAL_MS  = 300          # check for new logs every 0.3 s


# ── Session-state helpers ─────────────────────────────────────────────────────

def _ss(key: str, default):
    """Initialise a session-state key if absent, then return its value."""
    if key not in st.session_state:
        st.session_state[key] = default
    return st.session_state[key]


# ── Sidebar ───────────────────────────────────────────────────────────────────

def render_sidebar() -> str:
    """
    Render sidebar navigation.  Returns the selected page name.
    No internal technical details (port, DB path, baud) are shown.
    """
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <span class="brand-name">AccessOS</span>
                <span class="brand-sub">RFID Access Management</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        page = st.selectbox(
            "Navigation",
            options=["Monitoring Portal", "Admin Dashboard"],
            label_visibility="collapsed",
        )

    return page


# ── Monitoring Portal ─────────────────────────────────────────────────────────

def render_monitoring_portal(db: AccessDB) -> None:
    """
    Render the live attendance monitoring page.

    Auto-refresh strategy
    ---------------------
    1. st_autorefresh (if installed) triggers a rerun every POLL_INTERVAL_MS.
    2. On each rerun we compare the latest log id to the last-seen id stored
       in session state.  If equal, we skip re-fetching heavy data.
    3. Falls back to a manual Refresh button when the package isn't installed.
    """

    # ── Auto-refresh ticker
    if _HAS_AUTOREFRESH:
        st_autorefresh(interval=POLL_INTERVAL_MS, key="feed_refresh")
    
    # ── Check whether new data has arrived since last render
    latest_id = db.get_latest_log_id()
    last_seen  = _ss("last_log_id", -1)
    has_new    = latest_id != last_seen
    if has_new:
        st.session_state["last_log_id"] = latest_id

    # ── Page header
    st.markdown("# Monitoring Portal")
    st.markdown(
        f'<p class="page-subtitle">Real-time access event feed</p>',
        unsafe_allow_html=True,
    )

    # ── KPI stat cards
    stats = db.get_stats()
    c1, c2, c3, c4 = st.columns(4)
    kpis = [
        (c1, "Employees",     stats["total_employees"],   "",                   "accent"),
        (c2, "Active",        stats["active_employees"],  "authorised",         "green"),
        (c3, "Today's Scans", stats["today_scans"],       "granted access",     "accent"),
        (c4, "Unknown Scans", stats["unknown_today"],     "unregistered cards", "amber"),
    ]
    for col, label, value, sub, colour in kpis:
        with col:
            st.markdown(stat_card(label, value, sub, colour), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Main layout: feed left, employee history right
    left, right = st.columns([3, 2], gap="large")

    with left:
        section_label("Live Access Feed")

        logs_df = db.get_logs(limit=200)

        if logs_df.empty:
            st.info("No access events recorded yet. Scan a card to get started.")
        else:
            # Build a display-friendly copy
            display = logs_df[["Time", "Name", "Department", "Event"]].copy()
            display["Event"] = display["Event"].map({
                "access":  "✓ Granted",
                "blocked": "✗ Blocked",
                "unknown": "⚠ Unknown",
            }).fillna(display["Event"])

            st.dataframe(
                display,
                use_container_width=True,
                height=430,
                hide_index=True,
            )

        # Manual refresh fallback (always shown; useful even with autorefresh)
        col_btn, col_hint = st.columns([1, 4])
        with col_btn:
            if st.button("Refresh", key="manual_refresh"):
                st.session_state["last_log_id"] = -1
                st.rerun()
        with col_hint:
            if not _HAS_AUTOREFRESH:
                st.markdown(
                    f'<p style="font-family:\'DM Mono\',monospace; font-size:0.68rem; '
                    f'color:{PALETTE["text_dim"]}; padding-top:0.55rem;">'
                    f'Install <code>streamlit-autorefresh</code> for live updates</p>',
                    unsafe_allow_html=True,
                )
            elif has_new:
                st.markdown(
                    f'<p style="font-family:\'DM Mono\',monospace; font-size:0.68rem; '
                    f'color:{PALETTE["accent"]}; padding-top:0.55rem;">● Live</p>',
                    unsafe_allow_html=True,
                )

    with right:
        _render_employee_history(db)


def _render_employee_history(db: AccessDB) -> None:
    """Right-hand panel: employee selector + access history."""
    section_label("Employee History")

    employees = db.get_employees()

    if employees.empty:
        st.info("No employees registered yet.")
        return

    names = employees["name"].tolist()

    # ── Stable selectbox: store the selected index, not the name.
    #    This prevents the widget resetting after a rerun.
    _ss("emp_history_idx", 0)
    current_idx: int = st.session_state["emp_history_idx"]
    # Guard: if employees list shrank (deletion), clamp index
    current_idx = min(current_idx, len(names) - 1)

    selected_idx = st.selectbox(
        "Select Employee",
        options=range(len(names)),
        format_func=lambda i: names[i],
        index=current_idx,
        key="emp_history_select",
    )
    st.session_state["emp_history_idx"] = selected_idx

    row = employees.iloc[selected_idx]
    uid    = str(row["uid"])
    name   = str(row["name"])
    dept   = str(row["department"])
    status = str(row["status"])

    # ── Employee mini-card
    bg_e   = PALETTE["bg_elevated"]
    border = PALETTE["border"]
    t_muted= PALETTE["text_muted"]
    t_prim = PALETTE["text_primary"]

    st.markdown(
        f'<div class="emp-card">'
        f'  <div class="dept-label">{dept}</div>'
        f'  <div class="emp-name">{name}</div>'
        f'  <div>'
        f'    <span class="uid-tag">{uid}</span>'
        f'    {status_badge(status)}'
        f'  </div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── History table (only granted-access events for this employee)
    history = db.get_logs(uid=uid, limit=15, include_unknown=False)

    if history.empty:
        st.caption("No access history for this employee.")
    else:
        hist_display = history[["Time"]].copy()
        st.dataframe(
            hist_display,
            use_container_width=True,
            hide_index=True,
            height=min(380, 42 + len(hist_display) * 38),
        )


# ── Admin Dashboard ───────────────────────────────────────────────────────────

def render_admin_dashboard(db: AccessDB) -> None:
    """Render the admin control panel (registration + employee management)."""

    # Poll for new unregistered card scans on the admin page too
    if _HAS_AUTOREFRESH:
        st_autorefresh(interval=POLL_INTERVAL_MS, key="admin_refresh")

    st.markdown("# Admin Dashboard")
    st.markdown(
        '<p class="page-subtitle">Employee registration &amp; access control</p>',
        unsafe_allow_html=True,
    )

    _render_registration_panel(db)
    st.markdown("<hr>", unsafe_allow_html=True)
    _render_employee_management(db)


def _render_registration_panel(db: AccessDB) -> None:
    """
    Show a registration form when a new unregistered card has been scanned.
    Reads the UID from last_scan.txt (written by service.py).
    Validates the UID before rendering the form.
    """
    if not os.path.exists(LAST_SCAN_FILE):
        st.info(
            "No new card pending. Tap an unregistered card on the reader "
            "to begin registration."
        )
        return

    # ── Read and validate the pending UID
    try:
        with open(LAST_SCAN_FILE, "r", encoding="utf-8") as fh:
            raw_uid = fh.read(128)          # cap read length — path-traversal guard
    except OSError:
        st.error("Could not read the pending card file. Please try again.")
        return

    pending_uid = raw_uid.strip()

    # Light format check before displaying or using the value
    import re
    if not re.match(r"^[0-9A-Fa-f ]{1,64}$", pending_uid):
        st.error(
            "The scanned card UID contains unexpected characters and cannot be "
            "registered. Please re-scan the card."
        )
        if os.path.exists(LAST_SCAN_FILE):
            os.remove(LAST_SCAN_FILE)
        return

    # ── Banner
    st.markdown(
        f'<div class="new-card-banner">'
        f'  <span class="banner-icon">⚠</span>'
        f'  <div>'
        f'    <div class="banner-label">New Unregistered Card Detected</div>'
        f'    <div class="banner-uid">{pending_uid}</div>'
        f'  </div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    section_label("Register New Employee")

    with st.form("registration_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name", placeholder="e.g. Priya Sharma", max_chars=120)
        with col2:
            dept = st.text_input("Department", placeholder="e.g. Engineering", max_chars=80)
        submitted = st.form_submit_button("Register & Activate Card")

    if not submitted:
        return

    # ── Validate form inputs
    name = name.strip()
    dept = dept.strip()

    if not name or not dept:
        st.error("Both Name and Department are required.")
        return

    if len(name) > 120 or len(dept) > 80:
        st.error("Input exceeds maximum allowed length.")
        return

    # ── Persist
    try:
        db.upsert_employee(Employee(
            uid=pending_uid,
            name=name,
            department=dept,
            status="Active",
        ))
    except ValueError as exc:
        st.error(f"Registration failed: {exc}")
        return

    if os.path.exists(LAST_SCAN_FILE):
        os.remove(LAST_SCAN_FILE)

    st.success(f"✓  {name} registered and activated successfully.")
    st.session_state["emp_history_idx"] = 0    # reset history panel selection
    st.rerun()


def _render_employee_management(db: AccessDB) -> None:
    """Render the employee directory with inline block/unblock and delete controls."""
    section_label("Employee Directory")

    employees = db.get_employees()

    if employees.empty:
        st.info("No employees in the database.")
        return

    # ── Summary stat cards
    total   = len(employees)
    active  = int((employees["status"] == "Active").sum())
    blocked = total - active

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(stat_card("Total",   total,   "registered",   "accent"), unsafe_allow_html=True)
    with c2:
        st.markdown(stat_card("Active",  active,  "authorised",   "green"),  unsafe_allow_html=True)
    with c3:
        st.markdown(stat_card("Blocked", blocked, "unauthorised", "red"),    unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Delete confirmation state
    _ss("confirm_delete_uid", None)

    for _, row in employees.iterrows():
        _render_employee_row(db, row)


def _render_employee_row(db: AccessDB, row: pd.Series) -> None:
    """Render one employee row with status toggle and delete (with confirmation)."""
    uid       = str(row["uid"])
    name      = str(row["name"])
    dept      = str(row["department"])
    status    = str(row["status"])
    is_active = status == "Active"

    col_info, col_badge, col_toggle, col_delete = st.columns(
        [4, 1.5, 1.8, 1.5], gap="small"
    )

    with col_info:
        t_prim  = PALETTE["text_primary"]
        t_muted = PALETTE["text_muted"]
        st.markdown(
            f'<div style="padding:0.55rem 0;">'
            f'  <div style="font-family:\'Syne\',sans-serif; font-weight:600; '
            f'              color:{t_prim}; font-size:0.9rem;">{name}</div>'
            f'  <div style="font-family:\'DM Mono\',monospace; font-size:0.68rem; '
            f'              color:{t_muted}; margin-top:0.2rem;">'
            f'    {dept} &nbsp;·&nbsp; {uid}'
            f'  </div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with col_badge:
        st.markdown(
            f'<div style="padding:0.7rem 0;">{status_badge(status)}</div>',
            unsafe_allow_html=True,
        )

    with col_toggle:
        new_status = "Blocked" if is_active else "Active"
        btn_label  = "Block"   if is_active else "Unblock"
        btn_class  = "btn-danger" if is_active else "btn-warn"

        st.markdown(f"<div class='{btn_class}'>", unsafe_allow_html=True)
        if st.button(btn_label, key=f"toggle_{uid}"):
            try:
                db.set_employee_status(uid, new_status)
            except ValueError as exc:
                st.error(str(exc))
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with col_delete:
        confirming = st.session_state.get("confirm_delete_uid") == uid

        if confirming:
            # Show Confirm / Cancel pair
            ca, cb = st.columns(2)
            with ca:
                st.markdown("<div class='btn-danger'>", unsafe_allow_html=True)
                if st.button("Yes", key=f"confirm_yes_{uid}"):
                    try:
                        db.delete_employee(uid)
                    except ValueError as exc:
                        st.error(str(exc))
                    st.session_state["confirm_delete_uid"] = None
                    st.session_state["emp_history_idx"]    = 0
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)
            with cb:
                if st.button("No", key=f"confirm_no_{uid}"):
                    st.session_state["confirm_delete_uid"] = None
                    st.rerun()
        else:
            st.markdown("<div class='btn-danger'>", unsafe_allow_html=True)
            if st.button("Delete", key=f"delete_{uid}"):
                st.session_state["confirm_delete_uid"] = uid
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

    # Separator
    border = PALETTE["border"]
    st.markdown(
        f'<div class="emp-row-sep"></div>',
        unsafe_allow_html=True,
    )

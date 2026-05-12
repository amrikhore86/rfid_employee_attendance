# AccessOS — RFID Access Management System

A professional Streamlit dashboard for RFID-based employee access management, built around an Arduino RFID reader and SQLite.

---

## Project Structure

```
access_management/
├── app.py              # Entry point — page routing & session setup
├── database.py         # Data access layer (all SQL lives here)
├── service.py          # Hardware service — reads serial, logs scans
├── styles.py           # Design system — CSS tokens, inject_styles()
├── ui_components.py    # Reusable page renderers
├── requirements.txt
└── sounds/
    ├── 1.mp3           # Per-employee audio (optional)
    └── 2.mp3
```

---

## Setup

```bash
pip install -r requirements.txt
```

### 1 · Start the hardware service (serial reader)

Edit `CONFIG["PORT"]` in `service.py` to match your OS:
- Windows: `COM3`, `COM7`, …
- Linux: `/dev/ttyUSB0`, `/dev/ttyACM0`
- macOS: `/dev/cu.usbmodem…`

```bash
python service.py
```

### 2 · Launch the Streamlit dashboard

```bash
streamlit run app.py
```

---

## Pages

| Page | Description |
|------|-------------|
| **Monitoring Portal** | Live access event feed, per-employee history, headline stats |
| **Admin Dashboard**   | Register new cards, block/unblock employees, delete records |

---

## How card registration works

1. An unregistered card is tapped → `service.py` writes the UID to `last_scan.txt`.
2. The Admin Dashboard detects the file and shows a registration banner.
3. Admin enters a name + department → employee is saved to the DB and the file is removed.

---

## Design System

All visual tokens (colours, typography, spacing) are defined in `styles.py`.

| Token | Value |
|-------|-------|
| Background | `#0D0F14` |
| Surface | `#151820` |
| Accent | `#00E5C8` (electric cyan) |
| Fonts | Syne (headings) · DM Mono (data) |

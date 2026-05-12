"""
service.py — Hardware Interface Service
========================================
Background process that reads RFID UIDs from the Arduino over
serial, validates them against the database, and logs every scan
(including unknown / blocked) as a typed event in the DB.

Event types written to logs
---------------------------
  'access'  — registered Active employee; entry granted
  'blocked' — registered Blocked employee; entry denied
  'unknown' — UID not in employees table; registration needed

Run independently of the Streamlit app:
    python service.py

Configuration
-------------
Edit the CONFIG dict below.  PORT must match your OS:
  Windows  → 'COM7', 'COM3', ...
  Linux    → '/dev/ttyUSB0', '/dev/ttyACM0', ...
  macOS    → '/dev/cu.usbmodem...'
"""

from __future__ import annotations

import logging
import os
import sys
from datetime import datetime

import pygame
import serial

from database import AccessDB, EVENT_ACCESS, EVENT_BLOCKED, EVENT_UNKNOWN, TIMESTAMP_FMT

# ── Configuration ─────────────────────────────────────────────────────────────
CONFIG: dict = {
    "PORT":           "COM7",
    "BAUD":           9600,
    "SERIAL_TIMEOUT": 1,
    "LAST_SCAN_FILE": "last_scan.txt",
    # Map employee UIDs → audio clip paths (fallback to AUDIO_DEFAULT)
    "AUDIO_MAP": {
        "B9 50 F0 16": "sounds/1.mp3",
    },
    "AUDIO_DEFAULT": "sounds/2.mp3",
}

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("service.log", encoding="utf-8"),
    ],
)
log = logging.getLogger(__name__)


# ── Audio helpers ─────────────────────────────────────────────────────────────

def _init_audio() -> bool:
    """Initialise pygame mixer. Returns True on success."""
    try:
        pygame.mixer.init()
        log.info("Audio subsystem initialised.")
        return True
    except pygame.error as exc:
        log.warning("Audio unavailable: %s", exc)
        return False


def _play_sound(uid: str, audio_ready: bool) -> None:
    """Play the audio clip mapped to *uid*, or the default clip."""
    if not audio_ready:
        return
    path = CONFIG["AUDIO_MAP"].get(uid, CONFIG["AUDIO_DEFAULT"])
    if os.path.exists(path):
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play()
        except pygame.error as exc:
            log.warning("Could not play '%s': %s", path, exc)
    else:
        log.debug("Sound file not found: %s", path)


# ── Card processing ───────────────────────────────────────────────────────────

def process_scan(uid: str, db: AccessDB, audio_ready: bool) -> None:
    """
    Handle one RFID scan event end-to-end.

    Decision tree
    -------------
    1. Employee found + Active   → log 'access',  play audio.
    2. Employee found + Blocked  → log 'blocked',  no audio, warn operator.
    3. UID not in DB             → log 'unknown',  write last_scan.txt so
                                   the Streamlit admin panel can register it.

    All three outcomes are written to the logs table so the dashboard
    can display a complete picture including unknown and blocked attempts.
    """
    employee = db.get_employee(uid)

    if employee is None:
        # Unknown card — persist to DB and signal the dashboard
        db.insert_log(uid, EVENT_UNKNOWN)
        with open(CONFIG["LAST_SCAN_FILE"], "w", encoding="utf-8") as fh:
            fh.write(uid)
        log.warning("UNKNOWN TAG  │ %s — pending registration", uid)
        return

    if employee.status == "Active":
        db.insert_log(uid, EVENT_ACCESS)
        ts = datetime.now().strftime(TIMESTAMP_FMT)
        log.info("ACCESS GRANTED │ %s (%s) at %s", employee.name, uid, ts)
        _play_sound(uid, audio_ready)
    else:
        db.insert_log(uid, EVENT_BLOCKED)
        log.warning("ACCESS BLOCKED │ %s (%s) attempted entry.", employee.name, uid)


# ── Serial input parser ───────────────────────────────────────────────────────

def _parse_uid(line: str) -> str | None:
    """
    Extract UID from a line like 'Tag UID: B9 50 F0 16'.
    Returns the UID string, or None if the line format doesn't match.
    """
    if "Tag UID:" not in line:
        return None
    return line.split("Tag UID:", 1)[1].strip()


# ── Main service loop ─────────────────────────────────────────────────────────

def run_service() -> None:
    """Open the serial port and enter the scan loop until interrupted."""
    db = AccessDB()
    db.initialise()
    log.info("Database initialised.")

    audio_ready = _init_audio()

    try:
        ser = serial.Serial(
            CONFIG["PORT"],
            CONFIG["BAUD"],
            timeout=CONFIG["SERIAL_TIMEOUT"],
        )
        log.info(
            "Hardware service running on %s @ %d baud. "
            "Press Ctrl+C to stop.",
            CONFIG["PORT"], CONFIG["BAUD"],
        )
    except serial.SerialException as exc:
        log.critical(
            "Cannot open %s — %s\n"
            "Ensure the Arduino is connected and the Serial Monitor is closed.",
            CONFIG["PORT"], exc,
        )
        sys.exit(1)

    try:
        while True:
            if ser.in_waiting > 0:
                raw = ser.readline().decode("utf-8", errors="ignore").strip()
                uid = _parse_uid(raw)
                if uid:
                    process_scan(uid, db, audio_ready)
    except KeyboardInterrupt:
        log.info("Shutdown requested.")
    finally:
        ser.close()
        log.info("Serial port closed.")


if __name__ == "__main__":
    run_service()

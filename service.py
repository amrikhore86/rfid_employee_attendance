"""
service.py — Hardware Interface Service
========================================
Background process that reads RFID UIDs from the Arduino over
serial, validates them against the database, logs successful
access events, and plays per-employee audio feedback.

Run independently of the Streamlit app:
    python service.py

Architecture
------------
  Arduino (RFID reader)
      │  Serial / USB
      ▼
  service.py  ──→  system.db  (logs + employee lookup)
      │
      └──→  pygame (audio feedback)
      └──→  last_scan.txt  (IPC: signals Streamlit about new cards)

Configuration
-------------
All tuneable constants are at the top of this file under the
CONFIG section.  Adjust PORT to match your OS / device path:
  Windows  →  'COM7', 'COM3', ...
  Linux    →  '/dev/ttyUSB0', '/dev/ttyACM0', ...
  macOS    →  '/dev/cu.usbmodem...'
"""

from __future__ import annotations

import logging
import os
import sys
from datetime import datetime

import pygame
import serial

from database import AccessDB, TIMESTAMP_FMT

# ── Configuration ─────────────────────────────────────────────────────────────

CONFIG = {
    "PORT":           "COM7",     # Serial port for Arduino
    "BAUD":           9600,        # Must match Arduino sketch baud rate
    "SERIAL_TIMEOUT": 1,           # Seconds to wait for a serial read
    "LAST_SCAN_FILE": "last_scan.txt",  # IPC file for new-card registration
    # Map UIDs → audio files; anything unmatched plays the default sound
    "AUDIO_MAP": {
        "B9 50 F0 16": "sounds/1.mp3",
    },
    "AUDIO_DEFAULT": "sounds/2.mp3",
}

# ── Logging ────────────────────────────────────────────────────────────────────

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


# ── Audio helpers ──────────────────────────────────────────────────────────────

def _init_audio() -> bool:
    """Initialise pygame mixer.  Returns True on success."""
    try:
        pygame.mixer.init()
        log.info("Audio subsystem initialised.")
        return True
    except pygame.error as exc:
        log.warning("Audio unavailable: %s", exc)
        return False


def _play_sound(uid: str, audio_ready: bool) -> None:
    """Play the audio file mapped to *uid*, or the default clip."""
    if not audio_ready:
        return
    sound_file = CONFIG["AUDIO_MAP"].get(uid, CONFIG["AUDIO_DEFAULT"])
    if os.path.exists(sound_file):
        try:
            pygame.mixer.music.load(sound_file)
            pygame.mixer.music.play()
        except pygame.error as exc:
            log.warning("Could not play '%s': %s", sound_file, exc)
    else:
        log.debug("Sound file not found: %s", sound_file)


# ── Card processing ────────────────────────────────────────────────────────────

def process_scan(uid: str, db: AccessDB, audio_ready: bool) -> None:
    """
    Handle a single RFID scan event.

    Logic
    -----
    1. Look up the UID in the employees table.
    2. Active employee → insert a log record and play audio.
    3. Blocked employee → log the attempt; no entry granted.
    4. Unknown UID → write to last_scan.txt so the Streamlit
       Admin Dashboard can prompt registration.

    Parameters
    ----------
    uid:         The raw UID string from the Arduino.
    db:          Open database handle.
    audio_ready: Whether pygame audio was successfully initialised.
    """
    employee = db.get_employee(uid)

    if employee is None:
        # Signal the Streamlit admin panel about the new card
        with open(CONFIG["LAST_SCAN_FILE"], "w") as fh:
            fh.write(uid)
        log.info("NEW TAG detected: %s  → pending registration", uid)
        return

    if employee.status == "Active":
        db.insert_log(uid)
        ts = datetime.now().strftime(TIMESTAMP_FMT)
        log.info("ACCESS GRANTED  │ %s (%s) at %s", employee.name, uid, ts)
        _play_sound(uid, audio_ready)
    else:
        log.warning(
            "ACCESS BLOCKED  │ %s (%s) attempted entry.", employee.name, uid
        )


# ── Serial read loop ───────────────────────────────────────────────────────────

def _parse_uid(line: str) -> str | None:
    """
    Extract the UID from a line like ``Tag UID: B9 50 F0 16``.

    Returns the UID string, or None if the line format doesn't match.
    """
    if "Tag UID:" not in line:
        return None
    return line.split("Tag UID:", 1)[1].strip()


def run_service() -> None:
    """
    Open the serial port and enter the scan loop.

    Raises SystemExit on a fatal serial error.
    """
    db = AccessDB()
    db.initialise()
    log.info("Database initialised at system.db")

    audio_ready = _init_audio()

    try:
        ser = serial.Serial(
            CONFIG["PORT"],
            CONFIG["BAUD"],
            timeout=CONFIG["SERIAL_TIMEOUT"],
        )
        log.info("Hardware service started on %s @ %d baud", CONFIG["PORT"], CONFIG["BAUD"])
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
                raw   = ser.readline().decode("utf-8", errors="ignore").strip()
                uid   = _parse_uid(raw)
                if uid:
                    process_scan(uid, db, audio_ready)
    except KeyboardInterrupt:
        log.info("Shutdown requested — closing serial port.")
    finally:
        ser.close()


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    run_service()

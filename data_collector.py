"""Collect keyboard, mouse, and active-window activity into activity_log.csv.

Run this file while you work. Press Ctrl+C in the terminal to stop collection.
The collector records one row per minute with event counts, idle time, app name,
app category, and estimated tab/window switches.
"""

from __future__ import annotations

import csv
import os
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from threading import Lock

import psutil
from pynput import keyboard, mouse

try:
    import win32gui
    import win32process
except ImportError:  # pragma: no cover - only used when pywin32 is missing.
    win32gui = None
    win32process = None


LOG_FILE = Path("activity_log.csv")
SAMPLE_INTERVAL_SECONDS = 60

PRODUCTIVE_APPS = {
    "code",
    "visual studio code",
    "pycharm",
    "notepad",
    "excel",
    "word",
    "powerpoint",
    "terminal",
    "powershell",
    "cmd",
    "chrome",
    "edge",
    "firefox",
    "slack",
    "teams",
    "outlook",
}

NON_PRODUCTIVE_APPS = {
    "youtube",
    "netflix",
    "spotify",
    "vlc",
    "discord",
    "steam",
    "instagram",
    "facebook",
    "whatsapp",
    "telegram",
    "reddit",
    "game",
}


@dataclass
class ActivityState:
    event_count: int = 0
    last_event_time: float = time.time()
    last_app_name: str = ""
    tab_switches: int = 0


state = ActivityState()
state_lock = Lock()


def classify_app(app_name: str) -> str:
    """Classify an app/window title into a broad productivity category."""
    normalized = app_name.lower()

    if any(keyword in normalized for keyword in NON_PRODUCTIVE_APPS):
        return "non_productive"
    if any(keyword in normalized for keyword in PRODUCTIVE_APPS):
        return "productive"
    return "mixed"


def get_active_window_name() -> str:
    """Return the active foreground process/window name on Windows."""
    if win32gui is None or win32process is None:
        return "unknown"

    try:
        window = win32gui.GetForegroundWindow()
        _, process_id = win32process.GetWindowThreadProcessId(window)
        process = psutil.Process(process_id)
        title = win32gui.GetWindowText(window).strip()
        process_name = process.name()
        return f"{process_name} - {title}" if title else process_name
    except (psutil.Error, RuntimeError, OSError):
        return "unknown"


def ensure_log_file() -> None:
    """Create the CSV log file with headers if it does not already exist."""
    if LOG_FILE.exists():
        return

    with LOG_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "timestamp",
                "events_per_min",
                "idle_time",
                "app_name",
                "app_category",
                "tab_switches",
            ]
        )


def register_activity() -> None:
    """Increment activity counters when keyboard or mouse events happen."""
    with state_lock:
        state.event_count += 1
        state.last_event_time = time.time()


def on_key_press(_: keyboard.Key | keyboard.KeyCode | None) -> None:
    register_activity()


def on_mouse_event(*_: object) -> None:
    register_activity()


def write_minute_snapshot() -> None:
    """Write one aggregated minute of activity to activity_log.csv."""
    active_app = get_active_window_name()

    with state_lock:
        if active_app != state.last_app_name and state.last_app_name:
            state.tab_switches += 1

        idle_time = max(0, int(time.time() - state.last_event_time))
        row = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "events_per_min": state.event_count,
            "idle_time": idle_time,
            "app_name": active_app,
            "app_category": classify_app(active_app),
            "tab_switches": state.tab_switches,
        }

        state.event_count = 0
        state.tab_switches = 0
        state.last_app_name = active_app

    with LOG_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=row.keys())
        writer.writerow(row)

    print(
        f"[{row['timestamp']}] events={row['events_per_min']} "
        f"idle={row['idle_time']}s app={row['app_category']} "
        f"switches={row['tab_switches']}"
    )


def main() -> None:
    ensure_log_file()
    print(f"Writing activity snapshots to {os.path.abspath(LOG_FILE)}")
    print("Collecting activity. Press Ctrl+C to stop.")

    keyboard_listener = keyboard.Listener(on_press=on_key_press)
    mouse_listener = mouse.Listener(on_move=on_mouse_event, on_click=on_mouse_event, on_scroll=on_mouse_event)

    keyboard_listener.start()
    mouse_listener.start()

    try:
        while True:
            time.sleep(SAMPLE_INTERVAL_SECONDS)
            write_minute_snapshot()
    except KeyboardInterrupt:
        print("\nStopping collector.")
    finally:
        keyboard_listener.stop()
        mouse_listener.stop()


if __name__ == "__main__":
    main()

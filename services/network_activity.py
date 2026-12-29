"""Thread-safe in-memory record of real network operations."""

from datetime import datetime
from threading import Lock

_lock = Lock()
_events = []
_MAX_EVENTS = 300


def record_activity(operation, status, detail, duration=None):
    event = {
        "time": datetime.now().astimezone().strftime("%H:%M:%S"),
        "operation": str(operation),
        "status": str(status),
        "detail": str(detail),
        "duration": duration,
    }
    with _lock:
        _events.append(event)
        del _events[:-_MAX_EVENTS]
    return event


def get_activity():
    with _lock:
        return list(reversed(_events))

#!/usr/bin/env python3
"""
Start and stop a timer on the Stopwatch page from a script.

    python3 stopwatch.py start "Write the report"
    python3 stopwatch.py stop "Write the report"
"""

import sys
from datetime import datetime, timezone

from aw_client import ActivityWatchClient
from aw_core.models import Event

BUCKET = "aw-stopwatch"  # the bucket that the Stopwatch page uses


def start(client: ActivityWatchClient, label: str) -> None:
    now = datetime.now(timezone.utc)
    client.insert_event(
        BUCKET, Event(timestamp=now, data={"running": True, "label": label})
    )


def stop(client: ActivityWatchClient, label: str) -> int:
    """Stops every running timer with this label, and returns how many there were."""
    stopped = 0
    for event in client.get_events(BUCKET):
        if event.data.get("running") and event.data.get("label") == label:
            event.duration = datetime.now(timezone.utc) - event.timestamp
            event.data["running"] = False
            # The event still has its id, so this replaces the running one
            client.insert_event(BUCKET, event)
            stopped += 1
    return stopped


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("start", "stop"):
        sys.exit(__doc__)
    command, label = sys.argv[1:]
    client = ActivityWatchClient("stopwatch-script")
    # Does nothing if the bucket exists
    client.create_bucket(BUCKET, event_type="general.stopwatch")
    if command == "start":
        start(client, label)
    elif not stop(client, label):
        sys.exit(f"No running timer is called {label!r}")

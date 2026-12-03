"""Guard the scheduled daily publication against early GitHub cron dispatches."""
from __future__ import annotations

import os
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo


TIME_ZONE = "Europe/Moscow"
PUBLISH_NOT_BEFORE = time(7, 5)


def should_proceed(event_name: str, scheduled_publish: str, now: datetime) -> bool:
    """Allow manual runs; gate only enabled schedule-triggered production runs."""
    enabled_schedule = event_name == "schedule" and scheduled_publish.strip().lower() == "true"
    if not enabled_schedule:
        return True
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    local_now = now.astimezone(ZoneInfo(TIME_ZONE))
    return local_now.time().replace(tzinfo=None) >= PUBLISH_NOT_BEFORE


def main() -> int:
    now = datetime.now(ZoneInfo(TIME_ZONE))
    proceed = should_proceed(
        os.environ.get("EVENT_NAME", ""),
        os.environ.get("ENABLE_SCHEDULED_PUBLISH", ""),
        now,
    )
    output = Path(os.environ["GITHUB_OUTPUT"])
    with output.open("a", encoding="utf-8") as stream:
        stream.write(f"proceed={'true' if proceed else 'false'}\n")
    if proceed:
        print(f"Schedule gate passed at {now:%Y-%m-%d %H:%M:%S %Z}.")
    else:
        print(
            f"Early scheduled run blocked at {now:%Y-%m-%d %H:%M:%S %Z}; "
            "daily publication opens at 07:05 Europe/Moscow."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

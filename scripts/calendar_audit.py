"""Read-only check of the public Consultation calendar. No guest data."""
import json
import os
import sys
from datetime import date, datetime, timedelta, timezone
from http.client import HTTPException
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from zoneinfo import ZoneInfo

MOSCOW = ZoneInfo("Europe/Moscow")
ENDPOINT = "/api/event-types/consultation/slots"


def training_calendar():
    start = date(2026, 12, 25)
    days = [{"date": str(start + timedelta(days=i)), "slots": []} for i in range(14)]
    days[1]["slots"].append({"startAt": "2026-12-26T06:00:00Z", "endAt": "2026-12-26T06:30:00Z"})
    return {"timeZone": MOSCOW.key, "windowStart": str(start),
            "windowEndExclusive": str(start + timedelta(days=14)), "days": days}


def inspect_calendar(calendar):
    start = date.fromisoformat(calendar["windowStart"])
    end = date.fromisoformat(calendar["windowEndExclusive"])
    days = calendar["days"]
    if (calendar["timeZone"] != MOSCOW.key or end - start != timedelta(days=14)
            or not isinstance(days, list) or len(days) != 14):
        raise ValueError("Invalid calendar window")
    counts = {}
    weekends = []
    for i, day in enumerate(days):
        expected = start + timedelta(days=i)
        if day["date"] != str(expected) or not isinstance(day["slots"], list):
            raise ValueError("Missing or malformed day")
        counts[str(expected)] = len(day["slots"])
        for slot in day["slots"]:
            instant = datetime.fromisoformat(slot["startAt"])
            if instant.tzinfo is None or instant.astimezone(MOSCOW).date() != expected:
                raise ValueError("Invalid slot date")
            if expected.weekday() >= 5:
                weekends.append(instant.astimezone(MOSCOW).isoformat())
    return {"status": "finding" if weekends else "clear", "counts": counts,
            "slots": sum(counts.values()), "weekend_slots": len(weekends),
            "example": weekends[0] if weekends else None}


def collect(directory, app, training):
    url = urlsplit(app)
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or url.path not in ("", "/") or url.query or url.fragment):
        raise ValueError("APP_URL must be an HTTPS origin without credentials")
    directory.mkdir(parents=True, exist_ok=True)
    metadata = {"app": f"https://{url.netloc.lower()}", "endpoint": ENDPOINT,
                "mode": "training" if training else "live",
                "observed_at": datetime.now(timezone.utc).isoformat()}
    raw = None
    try:
        if training:
            raw = training_calendar()
        else:
            with urlopen(metadata["app"] + ENDPOINT, timeout=100) as response:
                raw = json.load(response)
        result = inspect_calendar(raw)
    except (OSError, HTTPException, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
        # A failed request or partial payload cannot establish a fix.
        result = {"status": "no_data", "error": type(error).__name__,
                  "http_status": getattr(error, "code", None)}

    for name, data in [("report", {"response": raw}), ("observations", result)]:
        (directory / f"{name}.json").write_text(json.dumps(metadata | data, indent=2) + "\n")
    print(metadata["mode"], result["status"], metadata["app"])


if __name__ == "__main__":
    collect(Path(sys.argv[1]), os.environ["APP_URL"], os.environ.get("TRAINING") == "true")

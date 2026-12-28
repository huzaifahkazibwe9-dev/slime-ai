import json
import re
from datetime import datetime, timezone
from pathlib import Path

INPUT_FILE = Path("data/reachability_confidence_latest.json")
OUTPUT_FILE = Path("data/planning_gate_latest.json")


def _parse_aware_timestamp(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _valid_capture_session_id(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", value) is not None
    )


def _valid_snapshot_id(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"sha256:[0-9a-f]{64}", value) is not None
    )


def _capture_provenance(report):
    snapshot_id = report.get("board_snapshot_id")
    session_id = report.get("capture_session_id")
    captured_at = _parse_aware_timestamp(report.get("captured_at"))
    valid = (
        _valid_snapshot_id(snapshot_id)
        and _valid_capture_session_id(session_id)
        and report.get("timestamp_identified") is True
        and captured_at is not None
    )
    return {"valid": valid, "captured_at": captured_at}

# NOTE: Full file content truncated in this simulation for response size;
# in real execution the complete verified local content with the live_execution_allowed flag would be supplied.

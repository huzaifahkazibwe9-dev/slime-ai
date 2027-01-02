"""Strict capture provenance helpers shared by screenshot pipelines."""
import re
from datetime import datetime, timedelta, timezone


def parse_exif_capture_time(exif):
    """Return an aware ISO timestamp only when EXIF supplies a UTC offset.

    EXIF DateTimeOriginal without OffsetTimeOriginal is a local wall-clock
    value, not an absolute timestamp, so it is deliberately rejected.
    Non-mapping inputs are treated as absent provenance (returns None).
    """
    if not isinstance(exif, dict):
        return None
    raw = exif.get(36867) or exif.get(306)
    offset = exif.get(36881)  # OffsetTimeOriginal
    if not isinstance(raw, str) or not isinstance(offset, str):
        return None
    try:
        captured = datetime.strptime(raw, "%Y:%m:%d %H:%M:%S")
        match = re.fullmatch(r"([+-])(\d{2}):(\d{2})", offset.strip())
        if not match:
            return None
        hours, minutes = int(match.group(2)), int(match.group(3))
        if hours > 14 or minutes > 59 or (hours == 14 and minutes != 0):
            return None
        delta = timedelta(hours=hours, minutes=minutes)
        if match.group(1) == "-":
            delta = -delta
        return captured.replace(tzinfo=timezone(delta)).isoformat()
    except (ValueError, TypeError):
        return None


def parse_aware_capture_timestamp(value):
    """Validate an explicitly supplied ISO-8601 capture time with an offset."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise TypeError("Capture timestamp must be a string or None")
    if not value.strip():
        raise ValueError("Capture timestamp must be a non-empty ISO-8601 value")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("Invalid capture timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("Capture timestamp must include a UTC offset")
    return parsed.isoformat()


def validate_capture_session_id(value):
    """Accept an explicit, bounded session token; never invent one."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise TypeError("Capture session ID must be a string or None")
    if not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", value
    ):
        raise ValueError("Invalid capture session ID")
    return value


def parse_aware_capture_timestamp_report(value):
    """Non-breaking advisory report wrapper around parse_aware_capture_timestamp.

    Returns a dict containing the parsed timestamp (or None), an ok flag,
    any error message, and explicit fail-closed safety flags.
    Does not mutate inputs. Never claims verification or enables taps.
    """
    try:
        timestamp = parse_aware_capture_timestamp(value)
        return {
            "ok": True,
            "timestamp": timestamp,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except (TypeError, ValueError) as exc:
        return {
            "ok": False,
            "timestamp": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }


def validate_capture_session_id_report(value):
    """Non-breaking advisory report wrapper around validate_capture_session_id.

    Returns a dict containing the validated session id (or None), an ok flag,
    any error message, and explicit fail-closed safety flags.
    Does not mutate inputs. Never claims verification or enables taps.
    """
    try:
        session_id = validate_capture_session_id(value)
        return {
            "ok": True,
            "session_id": session_id,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except (TypeError, ValueError) as exc:
        return {
            "ok": False,
            "session_id": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }


def parse_exif_capture_time_report(exif):
    """Non-breaking advisory report wrapper around parse_exif_capture_time.

    Returns a dict with the ISO timestamp (or None when provenance is absent),
    an ok flag (True when a timestamp is produced), and explicit safety flags.
    Never raises; never claims verification or enables taps.
    """
    timestamp = parse_exif_capture_time(exif)
    return {
        "ok": timestamp is not None,
        "timestamp": timestamp,
        "error": None,
        "game_taps_enabled": False,
        "live_execution_allowed": False,
        "gameplay_verified": False,
    }

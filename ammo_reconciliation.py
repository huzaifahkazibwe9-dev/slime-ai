"""Conservative ammunition evidence and simulation reconciliation.

This module never upgrades screenshot data to verified evidence. A human-
confirmed observation must carry explicit provenance, and simulated shot
consumption is checked independently from observed ammo.
"""


def _valid_count(value):
    return type(value) is int and value >= 0


def validate_ammo_observation(position_id, ammo, observations):
    """Validate one conveyor ammo reading against its capture provenance."""
    if not isinstance(position_id, str) or not position_id.strip():
        raise TypeError("position_id must be a non-empty string")
    if not isinstance(observations, dict):
        raise TypeError("observations must be a dict")

    capture_id = observations.get("capture_session_id")
    snapshot_id = observations.get("board_snapshot_id")
    timestamp = observations.get("observed_at")
    confirmed = observations.get("ammo_verified_by_user") is True

    checks = {
        "ammo_is_non_negative_integer": _valid_count(ammo),
        "position_identity_matches": (
            observations.get("position_id") == position_id
        ),
        "capture_session_present": (
            isinstance(capture_id, str) and bool(capture_id.strip())
        ),
        "board_snapshot_present": (
            isinstance(snapshot_id, str) and bool(snapshot_id.strip())
        ),
        "observation_timestamp_present": (
            isinstance(timestamp, str) and bool(timestamp.strip())
        ),
        "explicit_user_confirmation": confirmed,
    }
    return {
        "position_id": position_id,
        "ammo": ammo if _valid_count(ammo) else None,
        "capture_session_id": capture_id,
        "board_snapshot_id": snapshot_id,
        "observed_at": timestamp,
        "checks": checks,
        "verified": all(checks.values()),
        "source": "conveyor_visual_observation",
        "gameplay_verified": False,
        "game_taps_enabled": False,
        "live_execution_allowed": False,
    }


def reconcile_simulated_ammo(initial_ammo, shots_used, reported_remaining):
    """Check conservation of ammo across a hypothetical simulation."""
    valid = (
        _valid_count(initial_ammo)
        and _valid_count(shots_used)
        and _valid_count(reported_remaining)
    )
    if not valid:
        return {
            "consistent": False,
            "status": "INVALID_AMMUNITION_COUNTS",
            "expected_remaining": None,
            "gameplay_verified": False,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
        }

    expected = initial_ammo - shots_used
    consistent = expected >= 0 and reported_remaining == expected
    return {
        "consistent": consistent,
        "status": "RECONCILED" if consistent else "AMMUNITION_DELTA_MISMATCH",
        "expected_remaining": max(0, expected),
        "gameplay_verified": False,
        "game_taps_enabled": False,
        "live_execution_allowed": False,
    }


def validate_ammo_observation_report(position_id, ammo, observations):
    """Non-breaking advisory report wrapper around validate_ammo_observation.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing dict contract. Offline/advisory only.
    """
    try:
        result = validate_ammo_observation(position_id, ammo, observations)
        return {
            "ok": True,
            "result": result,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except (TypeError, ValueError) as exc:
        return {
            "ok": False,
            "result": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }


def reconcile_simulated_ammo_report(initial_ammo, shots_used, reported_remaining):
    """Non-breaking advisory report wrapper around reconcile_simulated_ammo.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing dict contract. Offline/advisory only.
    """
    try:
        result = reconcile_simulated_ammo(initial_ammo, shots_used, reported_remaining)
        return {
            "ok": True,
            "result": result,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except (TypeError, ValueError) as exc:
        return {
            "ok": False,
            "result": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }

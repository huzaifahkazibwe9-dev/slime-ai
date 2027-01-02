"""Strict normalization for simulated accessibility observations."""


def normalize_accessible_ids(observed):
    """Return shooter IDs from a resolver result without guessing its shape.

    None means no observed accessible shooters. Strings and mappings are
    rejected because iterating them would silently produce keys/characters.
    Individual items must be non-empty strings or non-bool integers.
    """
    if observed is None:
        return set()
    if isinstance(observed, (str, bytes, dict)):
        raise TypeError(
            "accessibility_resolver must return an iterable of shooter IDs, "
            "not a string or mapping"
        )
    result = set()
    try:
        for value in observed:
            if type(value) is bool or not isinstance(value, (str, int)):
                raise TypeError(
                    "shooter IDs must be non-empty strings or non-bool integers; "
                    f"got {value!r}"
                )
            if isinstance(value, str) and not value.strip():
                raise ValueError("shooter IDs must be non-empty strings")
            result.add(str(value))
    except TypeError as error:
        if "shooter IDs must be" in str(error):
            raise
        raise TypeError(
            "accessibility_resolver must return an iterable of shooter IDs"
        ) from error
    return result


def normalize_accessible_ids_report(observed):
    """Non-breaking advisory report wrapper around normalize_accessible_ids.

    Returns a dict containing ok, result (or None), error (or None), and
    explicit fail-closed safety flags.
    Wraps the existing set contract without changing it.
    Always includes game_taps_enabled=False, live_execution_allowed=False,
    and gameplay_verified=False. Never enables gameplay or claims verification.
    TypeError/ValueError from the underlying function are surfaced as ok=False.
    Offline/advisory only.
    """
    try:
        result = normalize_accessible_ids(observed)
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

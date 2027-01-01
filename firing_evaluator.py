"""Read-only firing path evaluation. Never performs game actions."""

from game_state import DIRECTIONS, GameState


def _require_entry_cell(entry_cell):
    if (
        not isinstance(entry_cell, (tuple, list))
        or len(entry_cell) != 2
        or any(type(v) is bool or not isinstance(v, int) for v in entry_cell)
    ):
        raise TypeError(
            "entry_cell must be a pair of integers (x, y); "
            f"got {entry_cell!r}"
        )
    return entry_cell[0], entry_cell[1]


def trace_firing_path(state, entry_cell, direction):
    """Find the first occupied board cell along a firing line."""
    if not isinstance(state, GameState):
        raise TypeError("Expected a GameState")
    if direction not in DIRECTIONS:
        raise ValueError(f"Unsupported direction: {direction}")

    x, y = _require_entry_cell(entry_cell)
    dx, dy = DIRECTIONS[direction]

    path_length = 0

    while 0 <= x < state.width and 0 <= y < state.height:
        path_length += 1
        colour = state.pixel_at(x, y)

        if colour is not None:
            return {
                "found": True,
                "cell": (x, y),
                "colour": colour,
                "distance": path_length - 1,
                "direction": direction,
                "gameplay_verified": False,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_actions_performed": False,
            }

        x += dx
        y += dy

    return {
        "found": False,
        "cell": None,
        "colour": None,
        "distance": None,
        "direction": direction,
        "gameplay_verified": False,
        "game_taps_enabled": False,
        "live_execution_allowed": False,
        "gameplay_actions_performed": False,
    }


def evaluate_firing_target(
    state,
    entry_cell,
    direction,
    shooter_colour=None,
):
    """Evaluate the first target without changing the game state."""
    if not isinstance(state, GameState):
        raise TypeError("Expected a GameState")
    if shooter_colour is not None:
        if type(shooter_colour) is bool or not isinstance(shooter_colour, str) or not shooter_colour.strip():
            raise TypeError(
                "shooter_colour must be a non-empty string or None; "
                f"got {shooter_colour!r}"
            )

    target = trace_firing_path(state, entry_cell, direction)

    if not target["found"]:
        target["colour_match"] = None
        target["status"] = "NO_TARGET"
        target["gameplay_verified"] = False
        target["game_taps_enabled"] = False
        target["live_execution_allowed"] = False
        target["gameplay_actions_performed"] = False
        return target

    if shooter_colour is None:
        target["colour_match"] = None
        target["status"] = "TARGET_FOUND_COLOUR_UNVERIFIED"
    else:
        matches = (
            target["colour"].strip().lower()
            == shooter_colour.strip().lower()
        )
        target["colour_match"] = matches
        target["status"] = (
            "MATCH" if matches else "BLOCKED_BY_DIFFERENT_COLOUR"
        )

    target["gameplay_verified"] = False
    target["game_taps_enabled"] = False
    target["live_execution_allowed"] = False
    target["gameplay_actions_performed"] = False
    return target


def evaluate_firing_target_report(
    state,
    entry_cell,
    direction,
    shooter_colour=None,
):
    """Non-breaking advisory report wrapper around evaluate_firing_target.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing function contract. Offline/advisory
    only. Does not mutate inputs. Always includes game_taps_enabled=False,
    live_execution_allowed=False, and gameplay_verified=False. Never enables
    gameplay taps.
    """
    try:
        result = evaluate_firing_target(
            state, entry_cell, direction, shooter_colour
        )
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


def trace_firing_path_report(state, entry_cell, direction):
    """Non-breaking advisory report wrapper around trace_firing_path.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing dict contract. Offline/advisory
    only. Does not mutate inputs. Always includes game_taps_enabled=False,
    live_execution_allowed=False, and gameplay_verified=False. Never enables
    gameplay taps.
    """
    try:
        result = trace_firing_path(state, entry_cell, direction)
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

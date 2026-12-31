"""Verified conveyor direction and screen-to-board geometry."""

import json
from math import floor, isfinite
from pathlib import Path

REFERENCE_SIZE = (1080, 2220)
REFERENCE_BOARD_BOUNDS = (201, 431, 881, 1113)
GRID_SIZE = (35, 35)

DIRECTIONS = {
    "bottom": "up",
    "right": "left",
    "top": "down",
    "left": "right",
}


def _require_numeric_pair(value, name):
    """Fail closed: value must be a length-2 sequence of numbers (not bool)."""
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise TypeError(f"{name} must be a length-2 sequence")
    for i, component in enumerate(value):
        if type(component) is bool or not isinstance(component, (int, float)) or not isfinite(component):
            raise TypeError(f"{name}[{i}] must be a number (not bool)")
    return value


def _require_numeric_quad(value, name):
    """Fail closed: value must be a length-4 sequence of numbers (not bool)."""
    if not isinstance(value, (list, tuple)) or len(value) != 4:
        raise TypeError(f"{name} must be a length-4 sequence")
    for i, component in enumerate(value):
        if type(component) is bool or not isinstance(component, (int, float)) or not isfinite(component):
            raise TypeError(f"{name}[{i}] must be a number (not bool)")
    return value


def calculate_firing_geometry(
    screen_center,
    segment,
    image_size,
    board_bounds=REFERENCE_BOARD_BOUNDS,
    grid_size=GRID_SIZE,
    position_verified=False,
):
    if not isinstance(segment, str):
        raise TypeError("segment must be a string")
    segment = segment.lower()

    if segment not in DIRECTIONS:
        raise ValueError(f"Unknown conveyor segment: {segment}")

    screen_center = _require_numeric_pair(screen_center, "screen_center")
    image_size = _require_numeric_pair(image_size, "image_size")
    board_bounds = _require_numeric_quad(board_bounds, "board_bounds")
    grid_size = _require_numeric_pair(grid_size, "grid_size")

    image_width, image_height = image_size

    if image_width <= 0 or image_height <= 0:
        raise ValueError("Invalid screenshot dimensions")

    sx, sy = screen_center
    scale_x = image_width / REFERENCE_SIZE[0]
    scale_y = image_height / REFERENCE_SIZE[1]

    left, top, right, bottom = board_bounds
    left *= scale_x
    right *= scale_x
    top *= scale_y
    bottom *= scale_y

    cols, rows = grid_size

    if cols <= 0 or rows <= 0:
        raise ValueError("Invalid board dimensions")

    cell_width = (right - left) / cols
    cell_height = (bottom - top) / rows

    if segment in ("bottom", "top"):
        col = floor((sx - left) / cell_width)
        col = max(0, min(cols - 1, col))
        row = rows if segment == "bottom" else -1
    else:
        row = floor((sy - top) / cell_height)
        row = max(0, min(rows - 1, row))
        col = cols if segment == "right" else -1

    direction = DIRECTIONS[segment]

    first_cells = {
        "up": (col, rows - 1),
        "down": (col, 0),
        "left": (cols - 1, row),
        "right": (0, row),
    }

    return {
        "segment": segment,
        "direction": direction,
        "origin": (col, row),
        "first_board_cell": first_cells[direction],
        "verified_direction": True,
        "verified_screen_position": bool(position_verified),
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "game_taps_enabled": False,
    }


def audit_saved_calibration(path="data/conveyor_calibration.json"):
    """Audit a saved conveyor calibration file.

    Fail closed: path must be str or Path. Type checks run before any
    filesystem access. Never enables gameplay taps.
    """
    if not isinstance(path, (str, Path)):
        raise TypeError("path must be a string or Path")
    data = json.loads(Path(path).read_text())
    if not isinstance(data, dict):
        raise ValueError("Calibration file must contain a JSON object")
    width, height = data["image_size"]
    results = []

    if not data.get("verified_by_user"):
        raise AssertionError("Calibration lacks user confirmation")

    for item in data["shooters"]:
        segment = item["segment"]

        result = calculate_firing_geometry(
            item["center"],
            segment,
            (width, height),
            position_verified=True,
        )

        assert result["direction"] == data["directions"][segment]
        assert result["verified_screen_position"]
        assert result["game_taps_enabled"] is False

        x, y = result["first_board_cell"]
        assert 0 <= x < GRID_SIZE[0]
        assert 0 <= y < GRID_SIZE[1]

        results.append((item["id"], result))

    return results


if __name__ == "__main__":
    print("SLIME AI — VERIFIED CONVEYOR CALIBRATION")
    print("=" * 45)

    results = audit_saved_calibration()

    for shooter_id, result in results:
        print(
            f"[PASS] {shooter_id}: "
            f"{result['direction']} | "
            f"origin={result['origin']} | "
            f"first cell={result['first_board_cell']}"
        )

    print(f"\n{len(results)}/8 calibration points passed.")
    print("Game taps remain disabled.")


def calculate_firing_geometry_report(
    screen_center,
    segment,
    image_size,
    board_bounds=REFERENCE_BOARD_BOUNDS,
    grid_size=GRID_SIZE,
    position_verified=False,
):
    """Non-breaking advisory report wrapper around calculate_firing_geometry.

    Returns a dict containing ok, result (or None), error (or None), and
    explicit fail-closed safety flags.
    Wraps the existing dict contract without changing it.
    Always includes game_taps_enabled=False, live_execution_allowed=False,
    and gameplay_verified=False. Never enables gameplay or claims verification.
    TypeError/ValueError from the underlying function are surfaced as ok=False.
    Offline/advisory only.
    """
    try:
        result = calculate_firing_geometry(
            screen_center,
            segment,
            image_size,
            board_bounds=board_bounds,
            grid_size=grid_size,
            position_verified=position_verified,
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

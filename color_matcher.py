import math
import json
import numpy as np
from pathlib import Path

BOARD_FILE = Path("data/vision_level39.json")
SHOOTER_FILE = Path("data/shooter_detection.json")
OUTPUT_FILE = Path("data/color_match_candidates.json")

THRESHOLD = 55.0


def rgb_distance(a, b):
    """Return Euclidean RGB distance. Fail closed on invalid or non-finite inputs."""
    for name, value in (("a", a), ("b", b)):
        if not isinstance(value, (list, tuple)):
            raise TypeError(f"{name} must be a length-3 sequence")
        if len(value) != 3:
            raise ValueError(f"{name} must be a length-3 sequence")
        for i, channel in enumerate(value):
            if type(channel) is bool or not isinstance(channel, (int, float)):
                raise TypeError(f"{name}[{i}] must be a finite number")
            if not math.isfinite(channel):
                raise ValueError(f"{name}[{i}] must be finite")
    return float(np.linalg.norm(
        np.array(a, dtype=float) -
        np.array(b, dtype=float)
    ))


def _valid_rgb(value):
    """Return True only for a length-3 sequence of finite numbers."""
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        return False
    for channel in value:
        if type(channel) is bool or not isinstance(channel, (int, float)):
            return False
        if not math.isfinite(channel):
            return False
    return True


def build_color_match_report(board_data, shooter_data, threshold=THRESHOLD):
    """Build a provisional colour-match candidate report.

    Pure function: no file I/O. Raises TypeError/ValueError on invalid structure.
    Always sets confirmed_targets=False and does not claim gameplay verification.
    """
    if not isinstance(board_data, dict):
        raise TypeError("board_data must be a dict")
    if not isinstance(shooter_data, dict):
        raise TypeError("shooter_data must be a dict")
    if type(threshold) is bool or not isinstance(threshold, (int, float)) or not math.isfinite(threshold) or threshold < 0:
        raise ValueError("threshold must be a finite non-negative number")

    raw_rgb = board_data.get("raw_rgb")
    if not isinstance(raw_rgb, list) or not raw_rgb:
        raise ValueError("board_data must contain a non-empty raw_rgb list of rows")
    if not all(isinstance(row, list) for row in raw_rgb):
        raise TypeError("raw_rgb rows must be lists")
    rows = len(raw_rgb)
    cols = len(raw_rgb[0]) if raw_rgb else 0
    if cols == 0 or any(len(row) != cols for row in raw_rgb):
        raise ValueError("raw_rgb must be a non-empty rectangular grid")

    for r, row in enumerate(raw_rgb):
        for c, sample in enumerate(row):
            if not _valid_rgb(sample):
                raise ValueError(f"Invalid RGB sample at ({r}, {c})")

    visible = shooter_data.get("visible_shooters")
    if not isinstance(visible, list):
        raise TypeError("shooter_data must contain a visible_shooters list")

    rgb_grid = np.array(raw_rgb, dtype=np.float32)
    results = []

    for index, shooter in enumerate(visible):
        if not isinstance(shooter, dict):
            raise TypeError(f"visible_shooters[{index}] must be a dict")
        color = shooter.get("color")
        if not isinstance(color, dict):
            raise TypeError(f"shooter {index} color must be a dict")
        shooter_rgb = color.get("rgb")
        if not _valid_rgb(shooter_rgb):
            raise ValueError(f"shooter {index} has invalid rgb")
        name = color.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"shooter {index} has invalid colour name")
        sid = shooter.get("id")
        if not isinstance(sid, (str, int)) or (isinstance(sid, str) and not sid.strip()):
            raise ValueError(f"shooter {index} has invalid id")
        ammo = shooter.get("ammo")
        if type(ammo) is bool or not isinstance(ammo, int) or ammo < 0:
            raise ValueError(f"shooter {index} has invalid ammo")

        distances = np.linalg.norm(
            rgb_grid - np.array(shooter_rgb, dtype=np.float32),
            axis=2
        )
        matches = np.argwhere(distances <= threshold)
        nearest = np.unravel_index(np.argmin(distances), distances.shape)

        result = {
            "shooter_id": sid,
            "color": name,
            "shooter_rgb": list(shooter_rgb),
            "ammo": ammo,
            "threshold": float(threshold),
            "matching_cells": int(len(matches)),
            "nearest_distance": round(float(distances[nearest]), 2),
            "nearest_cell": {
                "row": int(nearest[0]),
                "column": int(nearest[1]),
            },
            "sample_matches": [
                {
                    "row": int(y),
                    "column": int(x),
                    "distance": round(float(distances[y, x]), 2),
                    "board_rgb": [int(v) for v in rgb_grid[y, x]],
                }
                for y, x in matches[:15]
            ],
            "confirmed_targets": False,
        }
        results.append(result)

    return {
        "board_dimensions": [rows, cols],
        "matching_method": "RGB Euclidean distance",
        "threshold": float(threshold),
        "results": results,
        "confirmed_targets": False,
        "gameplay_colour_mapping_verified": False,
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "game_taps_enabled": False,
        "warning": (
            "Colour similarity does not confirm pixel occupancy "
            "or shooter reachability. Advisory only."
        ),
    }


def main():
    if not BOARD_FILE.exists() or not SHOOTER_FILE.exists():
        raise SystemExit(
            "Private Level 39 / shooter fixtures not present; "
            "colour matching skipped."
        )

    with open(BOARD_FILE) as f:
        board_data = json.load(f)
    with open(SHOOTER_FILE) as f:
        shooter_data = json.load(f)

    report = build_color_match_report(board_data, shooter_data)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(report, indent=2))

    print("SLIME AI — COLOUR MATCH CANDIDATES (advisory)")
    print("=" * 48)
    print("Board:", report["board_dimensions"])
    print("Results:", len(report["results"]))
    print("Confirmed targets:", report["confirmed_targets"])
    print("Game taps enabled:", report["game_taps_enabled"])
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()


def build_color_match_candidates_report(board_data, shooter_data, threshold=THRESHOLD):
    """Non-breaking advisory report wrapper around build_color_match_report.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing dict contract of build_color_match_report.
    Offline/advisory only. Always includes game_taps_enabled=False,
    live_execution_allowed=False, and gameplay_verified=False.
    Never enables gameplay taps. Does not mutate inputs.
    """
    try:
        result = build_color_match_report(board_data, shooter_data, threshold)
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


def rgb_distance_report(a, b):
    """Non-breaking advisory report wrapper around rgb_distance.

    Returns a dict with ok, result (float or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing float return contract on success.
    Offline/advisory only. Never enables gameplay taps. Does not mutate inputs.
    """
    try:
        result = rgb_distance(a, b)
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

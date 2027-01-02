#!/usr/bin/env python3
"""Read-only comparison of two Slime Loop board screenshots."""

import json
import math
import sys
from pathlib import Path
from PIL import Image
from statistics import median

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "data" / "screenshot_diff_latest.json"

REFERENCE_SIZE = (1080, 2220)
REFERENCE_BOUNDS = (201, 431, 881, 1113)
COLS = 35
ROWS = 35

# Ignore small rendering and compression differences.
CHANGE_THRESHOLD = 25


def board_geometry(image):
    if not hasattr(image, "size") or not isinstance(image.size, (tuple, list)) or len(image.size) != 2:
        raise TypeError("image must be a PIL Image (or object with a length-2 size attribute)")
    width, height = image.size
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0 for v in (width, height)):
        raise ValueError("image.size must contain positive finite numbers")
    sx = width / REFERENCE_SIZE[0]
    sy = height / REFERENCE_SIZE[1]

    left, top, right, bottom = REFERENCE_BOUNDS

    return (
        left * sx,
        top * sy,
        right * sx,
        bottom * sy,
    )


def cell_sample(image, bounds, col, row):
    if not isinstance(bounds, (list, tuple)) or len(bounds) != 4:
        raise TypeError("bounds must be a length-4 sequence of numbers")
    if any(type(v) is bool or not isinstance(v, (int, float)) or not math.isfinite(v) for v in bounds):
        raise TypeError("bounds elements must be finite numbers (not bool)")
    left, top, right, bottom = bounds
    if right <= left or bottom <= top:
        raise ValueError("bounds must have positive width and height")

    if type(col) is bool or type(row) is bool or not isinstance(col, int) or not isinstance(row, int):
        raise TypeError("col and row must be integers (not bool)")
    if col < 0 or row < 0 or col >= COLS or row >= ROWS:
        raise ValueError(f"col and row must be in [0, {COLS}) and [0, {ROWS})")

    cw = (right - left) / COLS
    ch = (bottom - top) / ROWS

    x0 = int(left + col * cw)
    x1 = int(left + (col + 1) * cw)
    y0 = int(top + row * ch)
    y1 = int(top + (row + 1) * ch)

    # Sample the central 40% of the tile to reduce edge effects.
    px0 = x0 + int((x1 - x0) * 0.30)
    px1 = x0 + int((x1 - x0) * 0.70)
    py0 = y0 + int((y1 - y0) * 0.30)
    py1 = y0 + int((y1 - y0) * 0.70)

    # Prefer get_flattened_data (Pillow >= 10.4); getdata is deprecated for removal in Pillow 14.
    cropped = image.crop((px0, py0, px1, py1))
    if hasattr(cropped, "get_flattened_data"):
        pixels = list(cropped.get_flattened_data())
    else:
        pixels = list(cropped.getdata())

    if not pixels:
        raise ValueError("Empty tile sample.")

    return tuple(
        median(pixel[channel] for pixel in pixels)
        for channel in range(3)
    )


def colour_difference(a, b):
    """Return mean absolute channel difference. Fail closed on invalid or non-finite inputs."""
    for name, value in (("a", a), ("b", b)):
        if not isinstance(value, (list, tuple)):
            raise TypeError(f"{name} must be a length-3 sequence")
        if len(value) != 3:
            raise ValueError(f"{name} must be a length-3 sequence")
        for i, channel in enumerate(value):
            if type(channel) is bool or not isinstance(channel, (int, float)):
                raise TypeError(f"{name}[{i}] must be a finite number (not bool)")
            if not math.isfinite(channel):
                raise ValueError(f"{name}[{i}] must be a finite number")

    return sum(abs(x - y) for x, y in zip(a, b)) / 3.0


def compare(before_path, after_path):
    if not isinstance(before_path, (str, Path)):
        raise TypeError("before_path must be a string or Path")
    if not isinstance(after_path, (str, Path)):
        raise TypeError("after_path must be a string or Path")
    before = Image.open(before_path).convert("RGB")
    after = Image.open(after_path).convert("RGB")

    if before.size != after.size:
        raise ValueError(
            f"Screenshot dimensions differ: "
            f"{before.size} versus {after.size}"
        )

    bounds = board_geometry(before)

    if bounds[2] > before.width or bounds[3] > before.height:
        raise ValueError("Calibrated board bounds exceed screenshot.")

    changes = []

    for row in range(ROWS):
        for col in range(COLS):
            old = cell_sample(before, bounds, col, row)
            new = cell_sample(after, bounds, col, row)

            difference = colour_difference(old, new)

            if difference >= CHANGE_THRESHOLD:
                changes.append({
                    "cell": [col, row],
                    "difference": round(difference, 2),
                    "before_rgb": [round(v) for v in old],
                    "after_rgb": [round(v) for v in new],
                })

    return {
        "before": str(before_path),
        "after": str(after_path),
        "image_size": list(before.size),
        "board_grid": [COLS, ROWS],
        "threshold": CHANGE_THRESHOLD,
        "changed_cell_count": len(changes),
        "changed_cells": changes,
        "interpretation": "candidate_visual_changes_only",
        "actual_firing_verified": False,
        "gameplay_access_enabled": False,
        "game_taps_enabled": False,
        "live_execution_allowed": False,
        "gameplay_verified": False,
    }


def main():
    if len(sys.argv) != 3:
        print("Usage:")
        print("python screenshot_diff.py BEFORE.jpg AFTER.jpg")
        return

    before = Path(sys.argv[1]).expanduser()
    after = Path(sys.argv[2]).expanduser()

    if not before.is_file() or not after.is_file():
        raise FileNotFoundError("One or both screenshot files were not found.")

    report = compare(before, after)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2))

    print("\nSLIME AI — SCREENSHOT DIFFERENCE")
    print("=" * 46)
    print("Before:", before)
    print("After: ", after)
    print("Changed candidate cells:", report["changed_cell_count"])

    for item in report["changed_cells"]:
        print(
            f"Cell {item['cell']} "
            f"difference={item['difference']}"
        )

    print("\nReport:", OUTPUT)
    print("These are visual candidates, not confirmed shots.")
    print("Actual firing verified: NO")
    print("Gameplay access enabled: NO")


if __name__ == "__main__":
    main()


def compare_report(before_path, after_path):
    """Non-breaking advisory report wrapper around compare.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. Exceptions from the underlying function (TypeError,
    ValueError, FileNotFoundError, etc.) surface as ok=False.
    No change to the existing dict contract of compare.
    Offline/advisory only. Always includes game_taps_enabled=False,
    live_execution_allowed=False, and gameplay_verified=False.
    Never enables gameplay taps.
    """
    try:
        result = compare(before_path, after_path)
        return {
            "ok": True,
            "result": result,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except Exception as exc:
        return {
            "ok": False,
            "result": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }


def board_geometry_report(image):
    """Non-breaking advisory report wrapper around board_geometry.

    Returns a dict with ok, result (tuple or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying pure function surface
    as ok=False. No change to the existing 4-tuple return contract on success.
    Offline/advisory only. Never enables gameplay taps. Does not mutate inputs.
    """
    try:
        result = board_geometry(image)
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


def cell_sample_report(image, bounds, col, row):
    """Non-breaking advisory report wrapper around cell_sample.

    Returns a dict with ok, result (RGB tuple or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying pure function surface
    as ok=False. No change to the existing 3-tuple return contract on success.
    Offline/advisory only. Never enables gameplay taps. Does not mutate inputs.
    """
    try:
        result = cell_sample(image, bounds, col, row)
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


def colour_difference_report(a, b):
    """Non-breaking advisory report wrapper around colour_difference.

    Returns a dict with ok, result (float or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying pure function surface
    as ok=False. No change to the existing float return contract on success.
    Offline/advisory only. Never enables gameplay taps. Does not mutate inputs.
    """
    try:
        result = colour_difference(a, b)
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

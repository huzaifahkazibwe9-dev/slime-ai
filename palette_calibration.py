"""Provisional shooter-to-foreground palette calibration.

Pure advisory function for offline use. Does not load private fixtures
by default and never claims gameplay verification.
"""

import json
from collections import defaultdict
from pathlib import Path

import numpy as np


BACKGROUND = {"cyan", "green"}


def calibrate_palette(board, rgb, shooters):
    """Return provisional distance rankings from shooters to board colour medians.

    board: list of list of colour names
    rgb: list of list of [r, g, b] or numpy array of shape (H, W, 3)
    shooters: list of dicts with at least "id", "color": {"name", "rgb"}

    Returns a list of advisory reports. Never mutates inputs.
    All results are provisional and not gameplay-verified.
    """
    if not isinstance(board, list) or not board or not all(isinstance(row, list) for row in board):
        raise TypeError("board must be a non-empty list of lists")
    height = len(board)
    width = len(board[0])
    if any(len(row) != width for row in board):
        raise ValueError("board must be rectangular")

    rgb_arr = np.asarray(rgb, dtype=float)
    if rgb_arr.shape != (height, width, 3):
        raise ValueError(f"rgb must have shape ({height}, {width}, 3)")

    if not isinstance(shooters, list):
        raise TypeError("shooters must be a list")

    profiles = defaultdict(list)
    for y, row in enumerate(board):
        for x, colour in enumerate(row):
            if colour is None:
                continue
            if type(colour) is bool or not isinstance(colour, str) or not colour.strip():
                raise ValueError(
                    f"Invalid colour label at ({y}, {x}): {colour!r}. "
                    "Expected non-empty non-whitespace string or None."
                )
            profiles[colour].append(rgb_arr[y, x])

    reports = []
    for shooter in shooters:
        if not isinstance(shooter, dict):
            raise TypeError("each shooter must be a dict")
        color = shooter.get("color")
        if not isinstance(color, dict) or "rgb" not in color:
            raise ValueError("shooter missing color.rgb")
        srgb = np.asarray(color["rgb"], dtype=float)
        if srgb.shape != (3,):
            raise ValueError("shooter color.rgb must be length-3")

        distances = []
        for colour, samples in profiles.items():
            if not samples:
                continue
            median = np.median(samples, axis=0)
            distance = float(np.linalg.norm(srgb - median))
            distances.append((distance, colour, median.tolist()))
        distances.sort(key=lambda item: item[0])

        reports.append({
            "shooter_id": shooter.get("id"),
            "shooter_color_name": color.get("name"),
            "shooter_rgb": srgb.astype(int).tolist(),
            "nearest": [
                {"colour": colour, "distance": dist, "median": med}
                for dist, colour, med in distances[:3]
            ],
            "provisional": True,
            "gameplay_verified": False,
            "live_execution_allowed": False,
            "game_taps_enabled": False,
        })

    return reports


def run_from_files(vision_path="data/vision_level39.json", shooter_path="data/shooter_detection.json"):
    """Optional CLI path that loads real files when present. Advisory only."""
    vision_path = Path(vision_path)
    shooter_path = Path(shooter_path)
    if not vision_path.is_file() or not shooter_path.is_file():
        print("Private calibration files not present; skipping file-based run.")
        print("Calibration remains provisional, not gameplay-verified.")
        return None

    vision = json.loads(vision_path.read_text())
    shooters = json.loads(shooter_path.read_text())["visible_shooters"]
    board = vision["board"]
    rgb = vision["raw_rgb"]
    reports = calibrate_palette(board, rgb, shooters)

    print("SHOOTER TO FOREGROUND PALETTE CALIBRATION")
    print("=" * 55)
    for report in reports:
        print(f"\n{report['shooter_id']} | {report['shooter_color_name']}")
        print("Shooter RGB:", report["shooter_rgb"])
        for near in report["nearest"]:
            print(
                f"  {near['colour']:8} distance={near['distance']:.2f} "
                f"median={near['median']}"
            )
    print("\nCalibration is provisional, not gameplay-verified.")
    return reports


if __name__ == "__main__":
    run_from_files()


def calibrate_palette_report(board, rgb, shooters):
    """Non-breaking advisory report wrapper around calibrate_palette.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing return contract (list of reports).
    Offline/advisory only. The wrapper itself does not mutate inputs.
    """
    try:
        result = calibrate_palette(board, rgb, shooters)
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

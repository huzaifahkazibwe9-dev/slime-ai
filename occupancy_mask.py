"""Provisional occupancy mask generation from a colour board.

This module provides a pure function for offline testing and a CLI path
that requires the private Level 39 vision fixture when present.
Never invents verified labels. Occupancy is always marked unverified.
"""

import json
from collections import Counter
from pathlib import Path

BACKGROUND = {"cyan", "green"}


def build_occupancy_mask(board):
    """Return a provisional occupancy mask dict for a 2-D colour board.

    board: list of lists of colour strings (or None).
    Background colours (cyan, green) are treated as unoccupied.
    Always sets verified=False. Does not claim gameplay accuracy.
    """
    if not isinstance(board, list):
        raise TypeError("board must be a non-empty list of rows")
    if not board:
        raise ValueError("board must be a non-empty list of rows")
    if not all(isinstance(row, list) for row in board):
        raise TypeError("board rows must be lists")
    width = len(board[0])
    if width == 0 or any(len(row) != width for row in board):
        raise ValueError("board must be a non-empty rectangular grid")

    mask = []
    counts = Counter()

    for row in board:
        mask_row = []
        for colour in row:
            if colour is not None and not isinstance(colour, str):
                raise TypeError("board cells must be strings or None")
            if isinstance(colour, str) and not colour.strip():
                raise ValueError("board cells must be non-empty colour labels or None")
            occupied = colour not in BACKGROUND and colour is not None
            mask_row.append(1 if occupied else 0)
            if occupied:
                counts[colour] += 1
        mask.append(mask_row)

    return {
        "width": width,
        "height": len(board),
        "background_candidates": sorted(BACKGROUND),
        "mask": mask,
        "foreground_counts": dict(counts),
        "foreground_total": sum(counts.values()),
        "verified": False,
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "game_taps_enabled": False,
    }


def main():
    vision_path = Path("data/vision_level39.json")
    if not vision_path.exists():
        raise SystemExit(
            "Private Level 39 vision fixture not present; "
            "occupancy mask generation skipped."
        )

    with vision_path.open() as f:
        data = json.load(f)
    board = data.get("board")
    result = build_occupancy_mask(board)

    out_path = Path("data/occupancy_mask.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2))

    print("PROVISIONAL OCCUPANCY MASK")
    print("Foreground cells:", result["foreground_total"])
    print("Background candidates:", BACKGROUND)

    for colour, count in sorted(result["foreground_counts"].items()):
        print(f"{colour:10}: {count}")

    print("\nSaved:", out_path)
    print("WARNING: Occupancy has not yet been verified against gameplay.")


if __name__ == "__main__":
    main()


def build_occupancy_mask_report(board):
    """Non-breaking advisory report wrapper around build_occupancy_mask.

    Returns a dict containing ok, result (or None), error (or None), and
    explicit fail-closed safety flags.
    Wraps the existing dict contract without changing it.
    Always includes game_taps_enabled=False, live_execution_allowed=False,
    and gameplay_verified=False. Never enables gameplay or claims verification.
    TypeError/ValueError from the underlying function are surfaced as ok=False.
    """
    try:
        result = build_occupancy_mask(board)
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

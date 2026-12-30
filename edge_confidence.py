import json
from pathlib import Path

def analyze_board(board):
    if not isinstance(board, list):
        raise TypeError("Board must be a list of rows")
    if not board:
        raise ValueError("Board must be a non-empty list")

    for row_index, row in enumerate(board):
        if not isinstance(row, list):
            raise TypeError(f"Board row {row_index} must be a list")
        if not row:
            raise ValueError("Every board row must be a non-empty list")

    width = len(board[0])
    if any(len(row) != width for row in board):
        raise ValueError("Board must be rectangular")

    height = len(board)
    for row in board:
        for colour in row:
            if not isinstance(colour, str):
                raise TypeError("Every board cell must contain a string colour label")
            if not colour.strip():
                raise ValueError("Every board cell must contain a non-empty colour label.")

    cells = []
    boundary_count = 0
    interior_count = 0

    for r, row in enumerate(board):
        output_row = []
        for c, colour in enumerate(row):
            boundary = (
                r == 0 or r == height - 1
                or c == 0 or c == width - 1
            )

            if boundary:
                confidence = "requires_confirmation"
                boundary_count += 1
            else:
                confidence = "provisional"
                interior_count += 1

            output_row.append({
                "row": r,
                "column": c,
                "colour": colour,
                "is_boundary": boundary,
                "confidence": confidence
            })
        cells.append(output_row)

    return {
        "grid_size": [height, width],
        "total_cells": height * width,
        "boundary_cells": boundary_count,
        "interior_cells": interior_count,
        "cells": cells,
        "all_cells_preserved": True,
        "tile_removals_verified": False,
        "board_transition_verified": False,
        "game_taps_enabled": False,
        "gameplay_verified": False,
        "live_execution_allowed": False
    }


def main():
    source = Path("data/vision_level39.json")
    destination = Path("data/edge_confidence_latest.json")

    if not source.exists():
        raise FileNotFoundError(f"Missing input: {source}")

    data = json.loads(source.read_text())
    board = data.get("board")

    report = analyze_board(board)
    report["source"] = str(source)
    report["source_grid_size"] = data.get("grid_size")

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2))

    print("\nBUILD 11E — EDGE CONFIDENCE")
    print("=" * 48)
    print(f"Grid: {report['grid_size'][0]} x {report['grid_size'][1]}")
    print(f"Total cells preserved: {report['total_cells']}")
    print(f"Boundary cells needing confirmation: {report['boundary_cells']}")
    print(f"Interior provisional cells: {report['interior_cells']}")
    print(f"Report: {destination}")
    print(f"All cells preserved: {report['all_cells_preserved']}")
    print(f"Tile removals verified: {report['tile_removals_verified']}")
    print(f"Board transition verified: {report['board_transition_verified']}")
    print(f"Gameplay taps enabled: {report['game_taps_enabled']}\nGameplay verified: {report['gameplay_verified']}\nLive execution allowed: {report['live_execution_allowed']}")


if __name__ == "__main__":
    main()


def analyze_board_report(board):
    """Non-breaking advisory report wrapper around analyze_board.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing return contract. Offline/advisory only.
    Does not mutate inputs.
    """
    try:
        result = analyze_board(board)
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

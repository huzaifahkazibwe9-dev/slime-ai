import json
import hashlib
import os
import tempfile
from pathlib import Path
from datetime import datetime, timezone

from screenshot_ingestor import extract_board

BASELINE = Path("data/board_baseline.json")
OBSERVATION = Path("data/board_observation_latest.json")
REPORT = Path("data/evidence_coordinator_latest.json")

EDGE_WIDTH = 2


def is_edge(row, col, rows, cols, width=EDGE_WIDTH):
    if rows < 2 * width or cols < 2 * width:
        raise ValueError(
            f"Board too small for edge width {width}: {rows}x{cols}"
        )
    return (
        row < width
        or row >= rows - width
        or col < width
        or col >= cols - width
    )


def audit_transition(previous, current):
    if not isinstance(previous, list) or not isinstance(current, list):
        raise TypeError("previous and current must be lists of lists")
    if not previous or not current:
        raise ValueError("Boards must be non-empty")
    if any(not isinstance(row, list) for row in previous + current):
        raise TypeError("Each board row must be a list")
    rows = len(previous)
    cols = len(previous[0]) if previous else 0
    if any(len(row) != cols for row in previous):
        raise ValueError("previous board is not rectangular")
    if len(current) != rows or any(len(row) != cols for row in current):
        raise ValueError("current board dimensions do not match previous")
    for board in (previous, current):
        for row in board:
            for cell in row:
                if cell is not None and not isinstance(cell, str):
                    raise TypeError("Cells must be str or None")

    changes = []
    edge_changes = []
    interior_changes = []
    for r in range(rows):
        for c in range(cols):
            if previous[r][c] != current[r][c]:
                changes.append((r, c, previous[r][c], current[r][c]))
                if is_edge(r, c, rows, cols):
                    edge_changes.append((r, c))
                else:
                    interior_changes.append((r, c))

    if not changes:
        status = "UNCHANGED"
        uniform_edge = False
    elif not interior_changes and edge_changes:
        # All changes are edge-only
        new_vals = {current[r][c] for r, c in edge_changes}
        if len(new_vals) == 1 and len(edge_changes) >= 3:
            status = "SUSPICIOUS_EDGE_ONLY_CHANGE"
            uniform_edge = True
        else:
            status = "EDGE_CHANGE_REQUIRES_REVIEW"
            uniform_edge = False
    elif interior_changes and not edge_changes:
        status = "INTERIOR_CHANGE_REQUIRES_REVIEW"
        uniform_edge = False
    else:
        status = "EDGE_CHANGE_REQUIRES_REVIEW" if not interior_changes else "INTERIOR_CHANGE_REQUIRES_REVIEW"
        if not interior_changes:
            status = "EDGE_CHANGE_REQUIRES_REVIEW"
        else:
            status = "INTERIOR_CHANGE_REQUIRES_REVIEW"
        uniform_edge = False

    # Recalculate status cleanly matching original logic
    if not changes:
        status = "UNCHANGED"
        uniform_edge = False
    elif len(interior_changes) == 0 and len(edge_changes) > 0:
        new_vals = {current[r][c] for r, c in edge_changes}
        if len(new_vals) == 1 and len(edge_changes) >= 3:
            status = "SUSPICIOUS_EDGE_ONLY_CHANGE"
            uniform_edge = True
        else:
            status = "EDGE_CHANGE_REQUIRES_REVIEW"
            uniform_edge = False
    elif len(interior_changes) > 0:
        status = "INTERIOR_CHANGE_REQUIRES_REVIEW"
        uniform_edge = False
    else:
        status = "EDGE_CHANGE_REQUIRES_REVIEW"
        uniform_edge = False

    return {
        "status": status,
        "changed_cells": len(changes),
        "edge_changes": len(edge_changes),
        "interior_changes": len(interior_changes),
        "uniform_edge_replacement": uniform_edge,
        "changes": changes,
        "transition_verified": False,
        "tile_removals_verified": False,
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "game_taps_enabled": False,
    }

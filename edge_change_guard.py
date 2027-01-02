def _valid_cell(value):
    """Accept None (empty) or a non-empty, non-whitespace string colour label.

    Returns True if valid, raises TypeError for non-string non-None, or
    returns False for empty/whitespace strings (semantic ValueError later).
    """
    if value is None:
        return True
    if type(value) is not str:
        raise TypeError("Cell must be None or a string colour label")
    if not value.strip():
        return False
    return True


def inspect_edge_changes(previous, current):
    if not isinstance(previous, list) or not isinstance(current, list):
        raise TypeError("Boards must be lists of rows")
    if not previous or not current:
        raise ValueError("Boards cannot be empty")

    if len(previous) != len(current):
        raise ValueError("Board row counts differ")

    for board_name, board in (("previous", previous), ("current", current)):
        for i, row in enumerate(board):
            if not isinstance(row, list):
                raise TypeError(
                    f"Board row {i} in {board_name} must be a list of cells"
                )

    rows = len(previous)
    cols = len(previous[0])

    if cols == 0:
        raise ValueError("Board cannot have empty rows")

    if any(len(row) != cols for row in previous + current):
        raise ValueError("Boards must be rectangular")

    for board_name, board in (("previous", previous), ("current", current)):
        for r, row in enumerate(board):
            for c, value in enumerate(row):
                try:
                    valid = _valid_cell(value)
                except TypeError as exc:
                    raise TypeError(
                        f"Invalid cell type at ({r},{c}) in {board_name}: {exc}"
                    ) from exc
                if not valid:
                    raise ValueError(
                        f"Invalid cell value at ({r},{c}) in {board_name}: "
                        "must be None or a non-empty non-whitespace string"
                    )

    changes = []

    for r in range(rows):
        for c in range(cols):
            old = previous[r][c]
            new = current[r][c]

            if old != new:
                edge = r in (0, rows - 1) or c in (0, cols - 1)
                changes.append({
                    "row": r,
                    "column": c,
                    "previous": old,
                    "current": new,
                    "edge": edge,
                })

    edge_changes = [item for item in changes if item["edge"]]
    interior_changes = [item for item in changes if not item["edge"]]

    replacement_counts = {}
    for item in edge_changes:
        colour = item["current"]
        replacement_counts[colour] = replacement_counts.get(colour, 0) + 1

    uniform_edge_replacement = (
        bool(edge_changes)
        and len(replacement_counts) == 1
    )

    suspicious = (
        len(changes) >= 3
        and len(interior_changes) == 0
        and uniform_edge_replacement
    )

    if not changes:
        status = "UNCHANGED"
    elif suspicious:
        status = "SUSPICIOUS_EDGE_ONLY_CHANGE"
    elif interior_changes:
        status = "INTERIOR_CHANGE_REQUIRES_VALIDATION"
    else:
        status = "EDGE_CHANGE_REQUIRES_VALIDATION"

    return {
        "status": status,
        "changed_cells": len(changes),
        "edge_changes": len(edge_changes),
        "interior_changes": len(interior_changes),
        "uniform_edge_replacement": uniform_edge_replacement,
        "replacement_counts": replacement_counts,
        "changes": changes,
        "board_transition_verified": False,
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "game_taps_enabled": False,
    }


def inspect_edge_changes_report(previous, current):
    """Non-breaking advisory report wrapper around inspect_edge_changes.

    Returns a dict containing ok, result (or None), error (or None), and
    explicit fail-closed safety flags.
    Wraps the existing dict contract without changing it.
    Always includes game_taps_enabled=False, live_execution_allowed=False,
    and gameplay_verified=False. Never enables gameplay or claims verification.
    TypeError/ValueError from the underlying function are surfaced as ok=False.
    """
    try:
        result = inspect_edge_changes(previous, current)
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

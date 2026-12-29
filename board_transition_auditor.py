import json
from pathlib import Path

BASELINE = Path("data/vision_level39.json")
OBSERVED = Path("data/board_observation_latest.json")
OUTPUT = Path("data/board_transition_report.json")



def audit_transition(before, after):
    if not isinstance(before, list) or not isinstance(after, list):
        raise TypeError("Boards must be lists of rows")

    if not before or len(before) != len(after):
        raise ValueError("Board row counts differ or are empty")

    for board_name, board in (("before", before), ("after", after)):
        for row_index, row in enumerate(board):
            if not isinstance(row, list):
                raise TypeError(f"{board_name} board row {row_index} must be a list")

    width = len(before[0])
    if width == 0 or any(len(row) != width for row in before + after):
        raise ValueError("Boards must be rectangular")

    for board_name, board in (("before", before), ("after", after)):
        for r, row in enumerate(board):
            for c, value in enumerate(row):
                if value is None:
                    continue
                if type(value) is not str:
                    raise TypeError(
                        f"Invalid cell type at ({r},{c}) in {board_name}: "
                        "must be None or a string"
                    )
                if not value.strip():
                    raise ValueError(
                        f"Invalid cell value at ({r},{c}) in {board_name}: "
                        "must be None or a non-empty non-whitespace string"
                    )

    removed = unchanged = added = recoloured = 0

    for r in range(len(before)):
        for c in range(width):
            old, new = before[r][c], after[r][c]

            if old is None and new is None:
                unchanged += 1
            elif old is not None and new is None:
                removed += 1
            elif old is None and new is not None:
                added += 1
            elif old == new:
                unchanged += 1
            else:
                recoloured += 1

    errors = []

    if added:
        errors.append("New occupied tiles appeared")

    if recoloured:
        errors.append("Existing tiles changed colour")

    return {
        "valid": not errors,
        "errors": errors,
        "rows": len(before),
        "columns": width,
        "removed": removed,
        "unchanged": unchanged,
        "added": added,
        "recoloured": recoloured,
        "before_occupied": sum(
            x is not None for row in before for x in row
        ),
        "after_occupied": sum(
            x is not None for row in after for x in row
        ),
        # Explicit fail-closed safety flags: never claim live verification
        "board_transition_verified": False,
        "gameplay_verified": False,
        "game_taps_enabled": False,
        "live_execution_allowed": False,
    }


def main():
    baseline = json.loads(BASELINE.read_text())
    report = {
        "observed_board_available": OBSERVED.exists(),
        "planning_allowed": False,
        "game_taps_enabled": False,
    }

    if OBSERVED.exists():
        observed = json.loads(OBSERVED.read_text())
        result = audit_transition(
            baseline["board"], observed["board"]
        )
        report["transition"] = result
        report["status"] = (
            "STRUCTURALLY_VALID" if result["valid"]
            else "INVALID_TRANSITION"
        )
    else:
        report["transition"] = None
        report["status"] = "PENDING_OBSERVED_BOARD"

    OUTPUT.write_text(json.dumps(report, indent=2))

    print("SLIME AI — BOARD TRANSITION AUDITOR")
    print("=" * 48)
    print("Observed board available:", report["observed_board_available"])
    print("Status:", report["status"])

    if report["transition"]:
        for key in ("removed", "unchanged", "added", "recoloured"):
            print(f"{key.capitalize()}: {report['transition'][key]}")
        for error in report["transition"]["errors"]:
            print("ERROR:", error)

    print("Planning allowed:", report["planning_allowed"])
    print("Game taps enabled:", report["game_taps_enabled"])
    print("Report:", OUTPUT)


if __name__ == "__main__":
    main()


def audit_transition_report(before, after):
    """Non-breaking advisory report wrapper around audit_transition.

    Returns a dict containing ok, result (or None), error (or None), and
    explicit fail-closed safety flags.
    Wraps the existing dict contract without changing it.
    Always includes game_taps_enabled=False, live_execution_allowed=False,
    and gameplay_verified=False. Never enables gameplay or claims verification.
    TypeError/ValueError from the underlying auditor are surfaced as ok=False.
    """
    try:
        result = audit_transition(before, after)
        return {
            "ok": bool(result.get("valid", False)),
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

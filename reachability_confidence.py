import argparse
import json
from pathlib import Path

from board_loader import load_board

INPUT_FILE = Path("data/reachability_audit.json")
OUTPUT_FILE = Path("data/reachability_confidence_latest.json")


def confidence_status(cell):
    """Read a confidence label without guessing when its format is unknown."""
    if isinstance(cell, str):
        return cell
    if isinstance(cell, dict):
        for key in ("status", "confidence_status", "confidence", "classification"):
            value = cell.get(key)
            if isinstance(value, str) and value:
                return value
    return "unknown"


def annotate_report(report, confidence_matrix):
    if not isinstance(report, dict):
        raise TypeError("report must be a dict")
    if not isinstance(confidence_matrix, list):
        raise TypeError("confidence_matrix must be a list")
    if not confidence_matrix:
        raise ValueError("Confidence matrix must be a non-empty list")

    height = len(confidence_matrix)
    width = len(confidence_matrix[0])

    if width == 0 or any(
        not isinstance(row, list) or len(row) != width
        for row in confidence_matrix
    ):
        raise ValueError("Confidence matrix must be rectangular")

    board_dimensions = report.get("board_dimensions")
    if board_dimensions != [width, height]:
        raise ValueError(
            "Confidence matrix dimensions do not match reachability report"
        )

    board_counts = {}
    for row in confidence_matrix:
        for cell in row:
            status = confidence_status(cell)
            board_counts[status] = board_counts.get(status, 0) + 1

    annotated_scenarios = 0
    confirmed_scenarios = 0
    uncertain_scenarios = 0

    for position in report.get("results", []):
        for scenario in position.get("scenarios", []):
            lane_cells = scenario.get("lane_cells", [])
            statuses = []

            for lane_cell in lane_cells:
                row = lane_cell.get("row")
                column = lane_cell.get("column")

                # Reject bool explicitly (bool is a subclass of int).
                if (
                    type(row) is not int
                    or type(column) is not int
                    or not (0 <= row < height and 0 <= column < width)
                ):
                    status = "unknown"
                else:
                    status = confidence_status(
                        confidence_matrix[row][column]
                    )

                lane_cell["confidence_status"] = status
                statuses.append(status)

            all_confirmed = bool(statuses) and all(
                status == "confirmed" for status in statuses
            )

            scenario["confidence_cell_counts"] = {
                status: statuses.count(status)
                for status in sorted(set(statuses))
            }
            scenario["confidence_eligible"] = all_confirmed

            # Existing eligibility is retained but can never be upgraded here.
            scenario["planning_eligible"] = (
                scenario.get("planning_eligible") is True and all_confirmed
            )

            annotated_scenarios += 1
            if all_confirmed:
                confirmed_scenarios += 1
            else:
                uncertain_scenarios += 1

    report["confidence_audit"] = {
        "source": "board_loader.load_board confidence matrix",
        "board_cell_counts": dict(sorted(board_counts.items())),
        "annotated_scenarios": annotated_scenarios,
        "confirmed_scenarios": confirmed_scenarios,
        "uncertain_scenarios": uncertain_scenarios,
        "all_lane_cells_confirmed": (
            annotated_scenarios > 0 and uncertain_scenarios == 0
        ),
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "game_taps_enabled": False,
        "confidence_verification_enabled": False,
        "source_snapshot_id": None,
        "snapshot_match_verified": False,
    }
    report["gameplay_verified"] = False
    report["live_execution_allowed"] = False
    report["game_taps_enabled"] = False
    return report


def observation_confidence(board):
    """Build a confidence matrix for a provisional screenshot board.

    Boundary cells require confirmation. Interior cells remain provisional.
    No cell is marked confirmed from screenshot data alone.
    """
    if not isinstance(board, list):
        raise TypeError("Board must be a list")
    if not board:
        raise ValueError("Board must be a non-empty list")
    if not isinstance(board[0], list):
        raise TypeError("Board rows must be lists")

    width = len(board[0])
    if width == 0:
        raise ValueError("Board must be rectangular")

    height = len(board)
    confidence = []

    for r, row in enumerate(board):
        if not isinstance(row, list):
            raise TypeError("Board rows must be lists")
        if len(row) != width:
            raise ValueError("Board must be rectangular")

        conf_row = []
        for c, colour in enumerate(row):
            if not isinstance(colour, str):
                raise TypeError("Invalid colour label")
            if not colour.strip():
                raise ValueError("Invalid colour label")

            if r in (0, height - 1) or c in (0, width - 1):
                conf_row.append("requires_confirmation")
            else:
                conf_row.append("provisional")
        confidence.append(conf_row)

    return confidence


def main():
    parser = argparse.ArgumentParser(
        description="Annotate reachability lanes with board confidence labels"
    )
    parser.add_argument("--input", default=str(INPUT_FILE))
    parser.add_argument(
        "--board",
        default=None,
        help="Optional screenshot-ingestor observation JSON",
    )
    parser.add_argument("--output", default=str(OUTPUT_FILE))
    args = parser.parse_args()

    report = json.loads(Path(args.input).read_text())
    confidence_snapshot_id = None
    confidence_snapshot_match_verified = False
    if args.board:
        source = json.loads(Path(args.board).read_text())
        from screenshot_observation_loader import _require_grid
        _require_grid(source)
        source_snapshot_id = source.get("snapshot_id")
        report_snapshot_id = report.get("board_snapshot_id")
        if (
            not isinstance(source_snapshot_id, str)
            or not source_snapshot_id
            or not isinstance(report_snapshot_id, str)
            or not report_snapshot_id
            or source_snapshot_id != report_snapshot_id
        ):
            raise ValueError(
                "Confidence screenshot snapshot does not match reachability audit"
            )
        confidence_matrix = observation_confidence(source["board"])
        confidence_snapshot_id = source_snapshot_id
        confidence_snapshot_match_verified = True
    else:
        board_data = load_board()
        confidence_matrix = board_data.get("confidence")

    if confidence_matrix is None:
        raise ValueError("No board confidence data is available")

    report = annotate_report(report, confidence_matrix)
    report["confidence_audit"]["source_snapshot_id"] = confidence_snapshot_id
    report["confidence_audit"]["snapshot_match_verified"] = (
        confidence_snapshot_match_verified
        and confidence_snapshot_id == report.get("board_snapshot_id")
    )
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2))

    audit = report["confidence_audit"]
    print("SLIME AI — BUILD 11G CONFIDENCE REACHABILITY")
    print("=" * 52)
    print("Board dimensions:", report["board_dimensions"])
    print("Board confidence counts:", audit["board_cell_counts"])
    print("Scenarios annotated:", audit["annotated_scenarios"])
    print("Confirmed scenarios:", audit["confirmed_scenarios"])
    print("Uncertain scenarios:", audit["uncertain_scenarios"])
    print("All lane cells confirmed:", audit["all_lane_cells_confirmed"])
    print("Gameplay verified:", audit["gameplay_verified"])
    print("Game taps enabled:", audit["game_taps_enabled"])
    print("Report:", output_path)


if __name__ == "__main__":
    main()


def annotate_report_report(report, confidence_matrix):
    """Non-breaking advisory report wrapper around annotate_report.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing dict contract. Offline/advisory only.
    Never enables gameplay taps.
    """
    try:
        result = annotate_report(report, confidence_matrix)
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


def observation_confidence_report(board):
    """Non-breaking advisory report wrapper around observation_confidence.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing list contract. Offline/advisory only.
    Never enables gameplay taps.
    """
    try:
        result = observation_confidence(board)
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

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

    report["confidence_summary"] = {
        "board_cell_counts": dict(sorted(board_counts.items())),
        "annotated_scenarios": annotated_scenarios,
        "confirmed_scenarios": confirmed_scenarios,
        "uncertain_scenarios": uncertain_scenarios,
        "confidence_eligible_scenarios": confirmed_scenarios,
    }
    report["gameplay_verified"] = False
    report.setdefault("game_taps_enabled", False)
    if report.get("game_taps_enabled") is not False:
        report["game_taps_enabled"] = False

    return report


def observation_confidence(board):
    """Mark every cell provisional/requires_confirmation from a screenshot board.

    No cell is marked confirmed. This is deliberate: screenshot colour labels
    are provisional until independently reviewed.
    """
    if not isinstance(board, list):
        raise TypeError("board must be a list")
    if not board:
        raise ValueError("board must be a non-empty list")
    if not isinstance(board[0], list):
        raise TypeError("board rows must be lists")
    width = len(board[0])
    if width == 0 or any(not isinstance(row, list) or len(row) != width for row in board):
        raise ValueError("board must be rectangular")

    height = len(board)
    confidence = []
    for r, row in enumerate(board):
        conf_row = []
        for c, colour in enumerate(row):
            if not isinstance(colour, str):
                raise TypeError("Invalid colour label: non-string cell")
            if not colour.strip():
                raise ValueError("Invalid colour label")
            edge = r in (0, height - 1) or c in (0, width - 1)
            conf_row.append("requires_confirmation" if edge else "provisional")
        confidence.append(conf_row)
    return confidence


import argparse
import json
from collections import Counter
from pathlib import Path

from board_loader import load_board
from region_graph import build_region_graph
from reachability_auditor import _audit_core

CALIBRATION_FILE = Path("data/conveyor_calibration.json")
OBSERVATIONS_FILE = Path("data/conveyor_visual_observations.json")
OUTPUT_FILE = Path("data/region_lane_mapping_latest.json")


def map_cell(cell, region_grid, confidence=None):
    row, col = cell.get("row"), cell.get("column")
    h, w = len(region_grid), len(region_grid[0])

    if type(row) is not int or type(col) is not int:
        raise ValueError("Invalid lane-cell coordinates")
    if not (0 <= row < h and 0 <= col < w):
        raise ValueError(f"Lane cell outside board: {(row, col)}")

    result = {
        "row": row,
        "column": col,
        "colour": cell.get("colour"),
        "region_id": region_grid[row][col],
    }
    if confidence is not None:
        result["board_confidence"] = confidence[row][col]
    return result


def map_lane_regions(board, graph, reachability, confidence=None):
    if not isinstance(board, list):
        raise TypeError("board must be a list")
    if not isinstance(graph, dict):
        raise TypeError("graph must be a dict")
    if not isinstance(reachability, dict):
        raise TypeError("reachability must be a dict")
    if confidence is not None and not isinstance(confidence, list):
        raise TypeError("confidence must be a list or None")
    if not board or not isinstance(board[0], list):
        raise ValueError("board must be a non-empty rectangular list of lists")
    h, w = len(board), len(board[0])
    region_grid = graph.get("cell_region_ids")

    if (
        not isinstance(region_grid, list)
        or len(region_grid) != h
        or any(not isinstance(row, list) or len(row) != w for row in region_grid)
    ):
        raise ValueError("Region coordinate grid is missing or invalid")

    if confidence is not None and (
        len(confidence) != h
        or any(len(row) != w for row in confidence)
    ):
        raise ValueError("Confidence grid dimensions do not match")

    positions = []
    mapped_count = 0

    for position in reachability.get("results", []):
        scenarios = []

        for item in position.get("scenarios", []):
            exposed = [
                map_cell(c, region_grid, confidence)
                for c in item.get("exposed_matching_cells", [])
            ]
            behind = [
                map_cell(c, region_grid, confidence)
                for c in item.get("matching_tiles_behind_blocker", [])
            ]
            lane = [
                map_cell(c, region_grid, confidence)
                for c in item.get("lane_cells", [])
            ]
            blocker = item.get("first_blocker")
            if blocker is not None:
                blocker = map_cell(blocker, region_grid, confidence)

            exposed_counts = Counter(c["region_id"] for c in exposed)
            behind_counts = Counter(c["region_id"] for c in behind)

            mapped_count += len(exposed) + len(behind) + len(lane)
            mapped_count += int(blocker is not None)

            scenarios.append({
                "target_colour": item.get("target_colour"),
                "status": item.get("status"),
                "exposed_matching_count": len(exposed),
                "exposed_cells": exposed,
                "exposed_region_counts": dict(sorted(exposed_counts.items())),
                "exposed_region_ids": sorted(exposed_counts),
                "behind_blocker_count": len(behind),
                "behind_blocker_cells": behind,
                "behind_blocker_region_counts": dict(sorted(behind_counts.items())),
                "behind_blocker_region_ids": sorted(behind_counts),
                "first_blocker": blocker,
                "lane_cells": lane,
            })

        positions.append({
            "position_id": position.get("position_id"),
            "direction": position.get("direction"),
            "first_cell": position.get("first_cell"),
            "observed_colour": position.get("observed_colour"),
            "observed_ammo": position.get("observed_ammo"),
            "identity_verified": False,
            "scenarios": scenarios,
        })

    all_cells_valid = all(
        bool(region_grid[c["row"]][c["column"]])
        for pos in positions
        for scenario in pos["scenarios"]
        for group in (
            scenario["exposed_cells"],
            scenario["behind_blocker_cells"],
            scenario["lane_cells"],
        )
        for c in group
    )

    return {
        "grid_size": [h, w],
        "region_count": graph["region_count"],
        "mapped_positions": len(positions),
        "mapped_cell_references": mapped_count,
        "positions": positions,
        "checks": {
            "region_coordinate_grid_matches_board": True,
            "all_mapped_cells_have_region_ids": all_cells_valid,
        },
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "shooter_identity_verified": False,
        "colour_mapping_verified": False,
        "planning_authorized": False,
        "game_taps_enabled": False,
        "limitations": [
            "Region mapping does not validate real-game colour classification.",
            "Shooter identities and shooter-to-board colour mappings remain unverified.",
            "Lane reachability is based on the existing read-only geometric audit.",
            "Boundary cells require confirmation; interior cells remain provisional.",
        ],
    }




def build_observation_confidence(board):
    """Mark screenshot-derived cells provisional; never mark them confirmed.

    Screenshot boards are expected to contain non-empty colour labels.
    Non-list rows and non-string cells raise TypeError (fail-closed).
    Empty/whitespace-only strings raise ValueError.
    Provisional confidence is never derived from invalid cell content.
    """
    if not isinstance(board, list):
        raise TypeError("Board must be a list")
    if not board:
        raise ValueError("Board must be a non-empty list")
    for row_index, row in enumerate(board):
        if not isinstance(row, list):
            raise TypeError(f"Board row {row_index} must be a list")
    height = len(board)
    width = len(board[0])
    if width < 1 or any(len(row) != width for row in board):
        raise ValueError("Board must be a non-empty rectangular grid")
    for row_index, row in enumerate(board):
        for col_index, colour in enumerate(row):
            if not isinstance(colour, str):
                raise TypeError(
                    f"Invalid colour label at ({row_index}, {col_index}): "
                    f"{colour!r}. Expected a string."
                )
            if not colour.strip():
                raise ValueError(
                    f"Invalid colour label at ({row_index}, {col_index}): "
                    f"{colour!r}. Expected a non-empty string."
                )
    return [
        [
            "requires_confirmation"
            if row in (0, height - 1) or col in (0, width - 1)
            else "provisional"
            for col in range(width)
        ]
        for row in range(height)
    ]


def audit_observation(board_data, calibration, observations):
    """Map calibrated lanes onto a screenshot board without authorizing moves."""
    from screenshot_observation_loader import _require_grid

    width, height, board, _ = _require_grid(board_data)
    confidence = build_observation_confidence(board)
    graph = build_region_graph(board)
    reachability = _audit_core({"board": board}, calibration, observations)
    report = map_lane_regions(
        board, graph, reachability, confidence=confidence
    )
    report["source"] = "screenshot_observation"
    report["snapshot_id"] = board_data["snapshot_id"]
    report["board_colour_truth_verified"] = False
    report["planning_authorized"] = False
    report["gameplay_verified"] = False
    report["live_execution_allowed"] = False
    report["game_taps_enabled"] = False
    report["confidence_summary"] = {
        "requires_confirmation": sum(
            cell == "requires_confirmation"
            for row in confidence for cell in row
        ),
        "provisional": sum(
            cell == "provisional"
            for row in confidence for cell in row
        ),
        "confirmed": 0,
    }
    if report["grid_size"] != [height, width]:
        raise ValueError("Mapped lane grid dimensions changed unexpectedly")
    return report


def audit_files(board_path=None, calibration_path=CALIBRATION_FILE,
                observations_path=OBSERVATIONS_FILE):
    if not isinstance(calibration_path, (str, Path)):
        raise TypeError("calibration_path must be a string or Path")
    if not isinstance(observations_path, (str, Path)):
        raise TypeError("observations_path must be a string or Path")
    if board_path is not None and not isinstance(board_path, (str, Path)):
        raise TypeError("board_path must be a string or Path or None")
    calibration = json.loads(Path(calibration_path).read_text())
    if not isinstance(calibration, dict):
        raise ValueError("calibration JSON must be an object")
    observations = json.loads(Path(observations_path).read_text())
    if not isinstance(observations, dict):
        raise ValueError("observations JSON must be an object")

    if board_path is not None:
        source = json.loads(Path(board_path).read_text())
        report = audit_observation(source, calibration, observations)
    else:
        loaded = load_board()
        board = loaded["board"]
        graph = build_region_graph(board)
        reachability = _audit_core(
            {"board": board}, calibration, observations
        )
        report = map_lane_regions(
            board, graph, reachability, confidence=loaded["confidence"]
        )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(report, indent=2))

    print("SLIME AI — BUILD 11AA REGION/LANE MAPPER")
    print("=" * 48)
    print("Grid:", report["grid_size"])
    print("Regions:", report["region_count"])
    print("Shooter positions:", report["mapped_positions"])
    print("Mapped cell references:", report["mapped_cell_references"])

    for position in report["positions"]:
        print("\n", position["position_id"], position["direction"])
        for scenario in position["scenarios"]:
            print(
                " ", scenario["target_colour"],
                "exposed=", scenario["exposed_matching_count"],
                "regions=", scenario["exposed_region_counts"],
                "behind=", scenario["behind_blocker_region_counts"],
            )

    for name, passed in report["checks"].items():
        print(f"[{'PASS' if passed else 'FAIL'}] {name}")

    print("Gameplay verified:", report["gameplay_verified"])
    print("Planning authorized:", report["planning_authorized"])
    print("Game taps enabled:", report["game_taps_enabled"])
    print("Report:", OUTPUT_FILE)

    if not all(report["checks"].values()):
        raise SystemExit("Build11AA checks failed")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Map shooter firing lanes onto board colour regions"
    )
    parser.add_argument(
        "--board",
        help="Optional screenshot-ingestor observation JSON",
    )
    parser.add_argument("--calibration", default=str(CALIBRATION_FILE))
    parser.add_argument("--observations", default=str(OBSERVATIONS_FILE))
    args = parser.parse_args()
    audit_files(
        board_path=args.board,
        calibration_path=args.calibration,
        observations_path=args.observations,
    )


def map_lane_regions_report(board, graph, reachability, confidence=None):
    """Non-breaking advisory report wrapper around map_lane_regions.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing return contract. Offline/advisory only.
    Does not mutate inputs.
    """
    try:
        result = map_lane_regions(board, graph, reachability, confidence)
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


def map_cell_report(cell, region_grid, confidence=None):
    """Non-breaking advisory report wrapper around map_cell.

    Returns a dict with ok, result (dict or None), error (or None), and explicit
    safety flags. TypeError/ValueError/AttributeError from the underlying
    function surface as ok=False. No change to the existing dict return contract
    on success. Offline/advisory only. Never enables gameplay taps. Does not
    mutate inputs.
    """
    try:
        result = map_cell(cell, region_grid, confidence)
        return {
            "ok": True,
            "result": result,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except (TypeError, ValueError, AttributeError) as exc:
        return {
            "ok": False,
            "result": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }


def build_observation_confidence_report(board):
    """Non-breaking advisory report wrapper around build_observation_confidence.

    Returns a dict with ok, result (list or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing list-of-lists return contract on success.
    Offline/advisory only. Never enables gameplay taps. Does not mutate inputs.
    """
    try:
        result = build_observation_confidence(board)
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

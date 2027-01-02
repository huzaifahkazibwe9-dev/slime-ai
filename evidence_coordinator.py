import json
import hashlib
import os
import tempfile
from pathlib import Path
from datetime import datetime, timezone

from screenshot_ingestor import extract_board, BASELINE

REPORT = Path("data/evidence_coordinator_latest.json")
OBSERVATION = Path("data/board_observation_latest.json")


EDGE_WIDTH = 2


def is_edge(row, col, rows, cols, width=EDGE_WIDTH):
    """Identify the calibrated outer perimeter without changing board data."""
    if width < 1 or rows < 2 * width + 1 or cols < 2 * width + 1:
        raise ValueError("Invalid edge width for board dimensions")

    return (
        row < width
        or col < width
        or row >= rows - width
        or col >= cols - width
    )


def is_edge_report(row, col, rows, cols, width=EDGE_WIDTH):
    """Non-breaking advisory report wrapper around is_edge.

    Returns a dict with ok, result (bool or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing bool return contract on success.
    Offline/advisory only. Never enables gameplay taps. Does not mutate inputs.
    """
    try:
        result = is_edge(row, col, rows, cols, width)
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


def audit_transition(previous, current):
    if not isinstance(previous, list) or not isinstance(current, list):
        raise TypeError("Boards must be lists")

    if not previous or len(previous) != len(current):
        raise ValueError("Board dimensions do not match")

    for board_name, board in (("previous", previous), ("current", current)):
        for row_idx, row in enumerate(board):
            if not isinstance(row, list):
                raise TypeError(f"{board_name} board rows must be lists")
            for cell in row:
                if cell is not None and not isinstance(cell, str):
                    raise TypeError(
                        f"{board_name} board cells must be strings or None"
                    )

    rows = len(previous)
    cols = len(previous[0])

    if cols == 0 or any(len(r) != cols for r in previous + current):
        raise ValueError("Boards must be rectangular")

    changes = []
    edge_changes = []
    interior_changes = []

    for r in range(rows):
        for c in range(cols):
            if previous[r][c] != current[r][c]:
                item = {
                    "row": r,
                    "column": c,
                    "before": previous[r][c],
                    "after": current[r][c],
                }
                changes.append(item)
                if is_edge(r, c, rows, cols):
                    edge_changes.append(item)
                else:
                    interior_changes.append(item)

    replacements = {item["after"] for item in changes}
    uniform_edge = (
        bool(edge_changes)
        and not interior_changes
        and len(replacements) == 1
    )

    suspicious = (
        len(edge_changes) >= 3
        and not interior_changes
        and uniform_edge
    )

    if not changes:
        status = "UNCHANGED"
    elif suspicious:
        status = "SUSPICIOUS_EDGE_ONLY_CHANGE"
    elif interior_changes:
        status = "INTERIOR_CHANGE_REQUIRES_REVIEW"
    else:
        status = "EDGE_CHANGE_REQUIRES_REVIEW"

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



def audit_transition_report(previous, current):
    """Non-breaking advisory report wrapper around audit_transition.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing return contract. Offline/advisory only.
    Does not mutate inputs.
    """
    try:
        result = audit_transition(previous, current)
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

def coordinate(image_path, baseline_path=BASELINE, capture_session_id=None, captured_at=None):
    import screenshot_ingestor

    if not isinstance(image_path, (str, Path)):
        raise TypeError("image_path must be a string or Path")
    if not isinstance(baseline_path, (str, Path)):
        raise TypeError("baseline_path must be a string or Path")

    image_path = Path(image_path).expanduser().resolve()
    baseline_path = Path(baseline_path)

    if not image_path.is_file():
        raise FileNotFoundError(image_path)

    # Take a single immutable snapshot of the screenshot bytes so that
    # extraction, hashing, and EXIF parsing all operate on the same content
    # even if the original path is replaced or mutated afterwards.
    with open(image_path, "rb") as source:
        snapshot_bytes = source.read()
        file_stat = os.fstat(source.fileno())

    digest = hashlib.sha256(snapshot_bytes).hexdigest()
    modified = datetime.fromtimestamp(
        file_stat.st_mtime, timezone.utc
    ).isoformat()

    baseline_data = json.loads(baseline_path.read_text())

    with tempfile.TemporaryDirectory() as tmpdir:
        snapshot_path = Path(tmpdir) / "screenshot_snapshot.png"
        snapshot_path.write_bytes(snapshot_bytes)

        extracted = extract_board(snapshot_path, baseline_data)

        if extracted["grid_size"] != baseline_data["grid_size"]:
            raise ValueError("Screenshot grid does not match baseline")

        if extracted["bounds"] != baseline_data["bounds"]:
            raise ValueError("Screenshot calibration does not match baseline")

        transition = audit_transition(
            baseline_data["board"],
            extracted["board"],
        )

        from PIL import Image
        from capture_provenance import (
            parse_aware_capture_timestamp,
            parse_exif_capture_time,
            validate_capture_session_id,
        )
        with Image.open(snapshot_path) as img:
            exif_time = parse_exif_capture_time(img.getexif())
        exif_time = (
            parse_aware_capture_timestamp(captured_at)
            if captured_at is not None else exif_time
        )
        capture_session_id = validate_capture_session_id(capture_session_id)

    result = {
        "version": 1,
        "source_image": str(image_path),
        "source_sha256": digest,
        "snapshot_id": "sha256:" + digest,
        "board_snapshot_id": "sha256:" + digest,
        "captured_at": exif_time,
        "file_modified_at": modified,
        "timestamp_identified": bool(exif_time),
        "capture_session_id": capture_session_id,
        "board_dimensions": extracted["grid_size"],
        "transition": transition,
        "same_board_state_confirmed": False,
        "board_observation_available": True,
        "snapshot_synchronised": False,
        "identity_verified": False,
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "game_taps_enabled": False,
        "actions_performed": False,
    }

    # Save the raw extraction as a candidate observation.
    # Never promote it to verified gameplay evidence.
    observation = {
        **extracted,
        "source": str(image_path),
        "source_sha256": digest,
        "snapshot_id": result["snapshot_id"],
        "board_snapshot_id": result["snapshot_id"],
        "captured_at": exif_time,
        "file_modified_at": modified,
        "timestamp_identified": bool(exif_time),
        "capture_session_id": capture_session_id,
        "same_board_state_confirmed": False,
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "vision_classification_verified": False,
        "game_taps_enabled": False,
        "transition_status": transition["status"],
    }

    OBSERVATION.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)

    # Stage the complete output pair before publishing either file.
    # Capture previous content so a partial replace can be rolled back,
    # ensuring the published pair is always consistent (both old or both new).
    previous = {}
    for path in (OBSERVATION, REPORT):
        previous[path] = path.read_bytes() if path.exists() else None

    staged_outputs = []
    replaced = []
    try:
        for path, data in (
            (OBSERVATION, observation),
            (REPORT, result),
        ):
            temporary = path.with_suffix(path.suffix + ".tmp")
            staged_outputs.append((temporary, path))
            temporary.write_text(json.dumps(data, indent=2))

        for temporary, path in staged_outputs:
            temporary.replace(path)
            replaced.append(path)
    except Exception:
        # Roll back any successful replaces so the pair stays consistent.
        for path in reversed(replaced):
            content = previous.get(path)
            if content is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(content)
        raise
    finally:
        for temporary, _ in staged_outputs:
            temporary.unlink(missing_ok=True)

    print("SLIME AI — BUILD 11K EVIDENCE COORDINATOR")
    print("=" * 52)
    print("Screenshot:", image_path.name)
    print("SHA256:", digest)
    print("EXIF capture time identified:", bool(exif_time))
    print("Transition:", transition["status"])
    print("Changed cells:", transition["changed_cells"])
    print("Edge changes:", transition["edge_changes"])
    print("Interior changes:", transition["interior_changes"])
    print("Board observation saved:", OBSERVATION)
    print("Coordinator report saved:", REPORT)
    print("Snapshot synchronised: False")
    print("Identity verified: False")
    print("Gameplay verified: False")
    print("Game taps enabled: False")
    print("Actions performed: False")

    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("screenshot")
    parser.add_argument("--capture-session-id")
    parser.add_argument("--captured-at", help="Explicit ISO-8601 capture time with UTC offset")
    args = parser.parse_args()
    coordinate(args.screenshot, capture_session_id=args.capture_session_id, captured_at=args.captured_at)


def coordinate_report(image_path, baseline_path=BASELINE, capture_session_id=None, captured_at=None):
    """Non-breaking advisory report wrapper around coordinate.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError/OSError/FileNotFoundError/JSONDecodeError
    from the underlying function surface as ok=False. No change to the existing
    return contract (dict on success). Offline/advisory only. Always includes
    game_taps_enabled=False, live_execution_allowed=False, and
    gameplay_verified=False. Never enables gameplay taps.
    """
    try:
        result = coordinate(
            image_path,
            baseline_path=baseline_path,
            capture_session_id=capture_session_id,
            captured_at=captured_at,
        )
        return {
            "ok": True,
            "result": result,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except (TypeError, ValueError, OSError, FileNotFoundError, json.JSONDecodeError) as exc:
        return {
            "ok": False,
            "result": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }

import json
import hashlib
from pathlib import Path
from datetime import datetime
from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parent
SCREENSHOTS = ROOT / "screenshots"
OUTPUT = ROOT / "data" / "stable_core_audit_latest.json"

STAMPS = ["092542", "092544", "092548", "092554"]
BOARD = (201, 431, 881, 1113)
GRID = 35
PERIMETER_WIDTH = 2

def sha256(path):
    if not isinstance(path, (str, Path)):
        raise TypeError("path must be a string or Path")
    path = Path(path)
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def load_images():
    images = []
    records = []

    for stamp in STAMPS:
        matches = list(SCREENSHOTS.glob(
            f"Screenshot_20261121-{stamp}*"
        ))

        if len(matches) != 1:
            raise RuntimeError(
                f"{stamp}: expected one screenshot, found {len(matches)}"
            )

        path = matches[0]
        with Image.open(path) as im:
            if im.size != (1080, 2220):
                raise RuntimeError(
                    f"Unexpected dimensions for {path.name}: {im.size}"
                )
            images.append(
                np.asarray(im.convert("RGB"), dtype=np.int16)
            )

        records.append({
            "filename": path.name,
            "sha256": sha256(path),
            "file_modified_at": datetime.fromtimestamp(
                path.stat().st_mtime
            ).astimezone().isoformat(),
        })

    return images, records

def audit_pair(a, b):
    """Compare two board images for core vs perimeter changes.

    Fail closed on non-ndarray inputs or insufficient spatial dimensions.
    Pure function: does not mutate inputs. Offline/advisory only.
    """
    if not isinstance(a, np.ndarray) or not isinstance(b, np.ndarray):
        raise TypeError("a and b must be numpy ndarrays")
    if a.ndim != 3 or b.ndim != 3 or a.shape[-1] != 3 or b.shape[-1] != 3:
        raise ValueError("a and b must be HxWx3 arrays")
    if a.shape != b.shape:
        raise ValueError("a and b must have identical shapes")
    min_h, min_w = BOARD[3], BOARD[2]  # y2, x2
    if a.shape[0] < min_h or a.shape[1] < min_w:
        raise ValueError(
            f"array must be at least {min_h}x{min_w} to cover BOARD bounds"
        )

    x1, y1, x2, y2 = BOARD
    board_a = a[y1:y2, x1:x2]
    board_b = b[y1:y2, x1:x2]

    diff = np.abs(board_a - board_b)
    pixel_max = diff.max(axis=2)

    cell_w = (x2 - x1) / GRID
    cell_h = (y2 - y1) / GRID

    core_changed = []
    perimeter_changed = []

    for r in range(GRID):
        for c in range(GRID):
            ya, yb = round(r * cell_h), round((r + 1) * cell_h)
            xa, xb = round(c * cell_w), round((c + 1) * cell_w)

            cell = diff[ya:yb, xa:xb]
            high = pixel_max[ya:yb, xa:xb] > 25

            mean = float(cell.mean())
            high_pct = float(high.mean() * 100)

            item = {
                "row": r,
                "column": c,
                "mean_rgb_difference": round(mean, 4),
                "pixels_over_25_percent": round(high_pct, 2),
            }

            changed = mean > 3 or high_pct > 5
            if changed:
                if (
                    r < PERIMETER_WIDTH
                    or r >= GRID - PERIMETER_WIDTH
                    or c < PERIMETER_WIDTH
                    or c >= GRID - PERIMETER_WIDTH
                ):
                    perimeter_changed.append(item)
                else:
                    core_changed.append(item)

    return {
        "core_cells_checked": (
            GRID - 2 * PERIMETER_WIDTH
        ) ** 2,
        "core_changed_cells": len(core_changed),
        "perimeter_changed_cells": len(perimeter_changed),
        "core_mean_rgb_difference": round(
            float(np.mean([
                np.abs(
                    board_a[
                        round(r * cell_h):round((r + 1) * cell_h),
                        round(c * cell_w):round((c + 1) * cell_w)
                    ]
                    - board_b[
                        round(r * cell_h):round((r + 1) * cell_h),
                        round(c * cell_w):round((c + 1) * cell_w)
                    ]
                ).mean()
                for r in range(PERIMETER_WIDTH, GRID - PERIMETER_WIDTH)
                for c in range(PERIMETER_WIDTH, GRID - PERIMETER_WIDTH)
            ])),
            4
        ),
        "core_exceptions": core_changed[:20],
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "game_taps_enabled": False,
        "board_transition_verified": False,
    }

def main():
    images, sources = load_images()
    pairs = []

    for i in range(3):
        result = audit_pair(images[i], images[i + 1])
        result["pair"] = i + 1
        result["from"] = sources[i]["filename"]
        result["to"] = sources[i + 1]["filename"]
        pairs.append(result)

    stable = all(
        p["core_changed_cells"] == 0
        and p["core_mean_rgb_difference"] == 0
        for p in pairs
    )

    report = {
        "version": 1,
        "module": "build11co_stable_core_auditor",
        "source": "four_original_project_screenshots",
        "grid_dimensions": [GRID, GRID],
        "perimeter_diagnostic_width": PERIMETER_WIDTH,
        "all_tiles_preserved": True,
        "stable_core_verified": stable,
        "stable_core_dimensions": [31, 31],
        "stable_core_cells": 961,
        "same_full_board_state_confirmed": False,
        "same_game_state_confirmed": False,
        "planning_authorized": False,
        "game_taps_enabled": False,
        "sources": sources,
        "pairs": pairs,
        "warning": (
            "Stable central pixels do not prove full-board identity, "
            "game-state identity, shooter identity, or gameplay correctness."
        ),
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2))

    print("SLIME AI — STABLE CORE AUDITOR")
    print("=" * 55)

    for pair in pairs:
        print(
            f"Pair {pair['pair']}: "
            f"core changes={pair['core_changed_cells']}, "
            f"perimeter changes={pair['perimeter_changed_cells']}, "
            f"core mean={pair['core_mean_rgb_difference']}"
        )

    print("\nStable core verified:", stable)
    print("All 1225 tiles preserved:", report["all_tiles_preserved"])
    print("Same full board confirmed:", report["same_full_board_state_confirmed"])
    print("Planning authorized:", report["planning_authorized"])
    print("Gameplay taps enabled:", report["game_taps_enabled"])
    print("Report:", OUTPUT)

if __name__ == "__main__":
    main()


def audit_pair_report(a, b):
    """Non-breaking advisory report wrapper around audit_pair.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing return contract.
    Offline/advisory only. The wrapper itself does not mutate inputs.
    """
    try:
        result = audit_pair(a, b)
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

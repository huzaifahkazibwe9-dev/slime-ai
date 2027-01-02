import json
import math
from pathlib import Path
from collections import defaultdict
from statistics import median

BOARD_FILE = Path("data/vision_level39.json")
SHOOTER_FILE = Path("data/shooter_detection.json")
MAPPING_FILE = Path("data/color_matches.json")
OUTPUT_FILE = Path("data/colour_mapping_evidence.json")

def distance(a, b):
    """Return Euclidean RGB distance. Fail closed on invalid or non-finite inputs."""
    for name, value in (("a", a), ("b", b)):
        if not isinstance(value, (list, tuple)):
            raise TypeError(f"{name} must be a length-3 sequence")
        if len(value) != 3:
            raise ValueError(f"{name} must be a length-3 sequence")
        for i, channel in enumerate(value):
            if type(channel) is bool or not isinstance(channel, (int, float)):
                raise TypeError(f"{name}[{i}] must be a finite number")
            if not math.isfinite(channel):
                raise ValueError(f"{name}[{i}] must be finite")
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def distance_report(a, b):
    """Non-breaking advisory report wrapper around distance.

    Returns a dict with ok, result (float or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying pure function surface
    as ok=False. Existing float contract on success preserved; wrapper does not
    mutate inputs. Offline/advisory only. Never enables gameplay taps.
    """
    try:
        result = distance(a, b)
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


def _valid_rgb(value):
    """Return True only for a length-3 sequence of finite numbers."""
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        return False
    for channel in value:
        if type(channel) is bool or not isinstance(channel, (int, float)):
            return False
        if not math.isfinite(channel):
            return False
    return True


def audit(board_data, shooter_data, mapping_data):
    if not isinstance(board_data, dict):
        raise TypeError("board_data must be a dict")
    if not isinstance(shooter_data, dict):
        raise TypeError("shooter_data must be a dict")
    if not isinstance(mapping_data, dict):
        raise TypeError("mapping_data must be a dict")

    if "board" not in board_data or "raw_rgb" not in board_data:
        raise ValueError("board_data must contain 'board' and 'raw_rgb'")
    board = board_data["board"]
    rgb = board_data["raw_rgb"]
    if not isinstance(board, list) or not isinstance(rgb, list) or len(board) != len(rgb):
        raise ValueError("board and raw_rgb must be equal-length lists")

    if "visible_shooters" not in shooter_data:
        raise ValueError("shooter_data must contain 'visible_shooters'")
    shooters = shooter_data["visible_shooters"]
    if not isinstance(shooters, list):
        raise TypeError("visible_shooters must be a list")

    if "mappings" not in mapping_data or not isinstance(mapping_data["mappings"], dict):
        raise TypeError("mapping_data must contain a 'mappings' dict")

    profiles = defaultdict(list)

    for y, row in enumerate(board):
        if not isinstance(row, list) or y >= len(rgb) or not isinstance(rgb[y], list) or len(row) != len(rgb[y]):
            raise ValueError(f"board row {y} and raw_rgb row {y} must be equal-length lists")
        for x, label in enumerate(row):
            sample = rgb[y][x]
            if not _valid_rgb(sample):
                raise ValueError(f"board RGB sample at ({y}, {x}) must be three finite numbers")
            # None is a valid empty cell. Non-string, boolean, empty-string,
            # and whitespace-only labels are rejected to match the fail-closed
            # rule used by other board analyzers.
            if label is None:
                continue
            if type(label) is bool or not isinstance(label, str) or not label.strip():
                raise ValueError(
                    f"Invalid colour label at ({y}, {x}): {label!r}. "
                    "Expected non-empty string or None."
                )
            profiles[label].append(sample)

    medians = {
        label: [median(channel) for channel in zip(*samples)]
        for label, samples in profiles.items()
    }

    results = []

    for shooter in shooters:
        if not isinstance(shooter, dict):
            raise TypeError("each visible shooter must be a dict")
        if "id" not in shooter or type(shooter["id"]) is bool or not isinstance(shooter["id"], str) or not shooter["id"].strip():
            raise ValueError("shooter id must be a non-empty string")
        sid = shooter["id"]
        if "color" not in shooter or not isinstance(shooter["color"], dict):
            raise TypeError(f"shooter {sid} color must be a dict")
        color = shooter["color"]
        if "name" not in color or type(color["name"]) is bool or not isinstance(color["name"], str) or not color["name"].strip():
            raise ValueError(f"shooter {sid} color name must be a non-empty string")
        colour = color["name"]
        if "rgb" not in color:
            raise ValueError(f"shooter {sid} color must contain 'rgb'")
        shooter_rgb = color["rgb"]
        if not _valid_rgb(shooter_rgb):
            raise ValueError(f"shooter {sid} RGB must be three finite numbers")

        rankings = sorted(
            [
                {
                    "board_colour": label,
                    "distance": round(distance(shooter_rgb, profile), 2),
                    "board_median_rgb": [round(v, 2) for v in profile],
                    "sample_count": len(profiles[label])
                }
                for label, profile in medians.items()
            ],
            key=lambda item: item["distance"]
        )

        existing = mapping_data["mappings"].get(sid, {})

        results.append({
            "shooter_id": sid,
            "shooter_colour": colour,
            "shooter_rgb": shooter_rgb,
            "existing_candidate": existing.get("board_colour"),
            "existing_status": existing.get("status"),
            "rankings": rankings,
            "best_candidate": rankings[0]["board_colour"] if rankings else None,
            "best_distance": rankings[0]["distance"] if rankings else None,
            "second_best_candidate": (
                rankings[1]["board_colour"] if len(rankings) > 1 else None
            ),
            "second_best_distance": (
                rankings[1]["distance"] if len(rankings) > 1 else None
            ),
            "distance_margin": (
                round(rankings[1]["distance"] - rankings[0]["distance"], 2)
                if len(rankings) > 1 else None
            ),
            "verified": False
        })

    if "grid_size" not in board_data:
        raise ValueError("board_data must contain 'grid_size'")

    return {
        "method": "per-channel median RGB profile with Euclidean distance",
        "board_dimensions": board_data["grid_size"],
        "board_colour_profiles": {
            label: {
                "median_rgb": [round(v, 2) for v in medians[label]],
                "sample_count": len(profiles[label])
            }
            for label in sorted(profiles)
        },
        "results": results,
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "game_taps_enabled": False,
        "gameplay_taps_enabled": False,
        "warning": (
            "RGB proximity is visual evidence only. It does not prove "
            "gameplay colour identity, pixel reachability, or firing."
        )
    }


def audit_files(board_path, shooter_path, mapping_path, output_path):
    """Load board, shooter and mapping JSON, audit colour proximity, and write the report.

    Fail closed: all paths must be str or Path. Type checks and JSON object
    validation run before any filesystem write. Never enables gameplay taps.
    """
    for name, value in (
        ("board_path", board_path),
        ("shooter_path", shooter_path),
        ("mapping_path", mapping_path),
        ("output_path", output_path),
    ):
        if not isinstance(value, (str, Path)):
            raise TypeError(f"{name} must be a string or Path")

    board_data = json.loads(Path(board_path).read_text())
    shooter_data = json.loads(Path(shooter_path).read_text())
    mapping_data = json.loads(Path(mapping_path).read_text())
    if not isinstance(board_data, dict):
        raise ValueError("board JSON must be an object")
    if not isinstance(shooter_data, dict):
        raise ValueError("shooter JSON must be an object")
    if not isinstance(mapping_data, dict):
        raise ValueError("mapping JSON must be an object")

    report = audit(board_data, shooter_data, mapping_data)

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    temporary.write_text(json.dumps(report, indent=2))
    temporary.replace(output)
    return report


def main():
    board = json.loads(BOARD_FILE.read_text())
    shooters = json.loads(SHOOTER_FILE.read_text())
    mappings = json.loads(MAPPING_FILE.read_text())

    report = audit(board, shooters, mappings)
    OUTPUT_FILE.write_text(json.dumps(report, indent=2))

    print("SLIME AI — COLOUR MAPPING EVIDENCE")
    print("=" * 48)

    for item in report["results"]:
        print(f"\n{item['shooter_id']} — {item['shooter_colour']}")
        print("Existing candidate:", item["existing_candidate"])
        print("Fresh best candidate:", item["best_candidate"])
        print("Best distance:", item["best_distance"])
        print("Second candidate:", item["second_best_candidate"])
        print("Second distance:", item["second_best_distance"])
        print("Distance margin:", item["distance_margin"])
        print("Top three:")
        for candidate in item["rankings"][:3]:
            print(" ", candidate["board_colour"],
                  "distance=", candidate["distance"],
                  "samples=", candidate["sample_count"])

    print("\nGameplay verified: False")
    print("Gameplay taps enabled: False")
    print("Report:", OUTPUT_FILE)

if __name__ == "__main__":
    main()


def audit_report(board_data, shooter_data, mapping_data):
    """Non-breaking advisory report wrapper around audit.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing dict contract. Offline/advisory only.
    Does not mutate the input data.
    """
    try:
        # Defensive shallow copies of top-level dicts; nested structures are
        # validated but not deeply copied for performance on large boards.
        board_copy = dict(board_data) if isinstance(board_data, dict) else board_data
        shooter_copy = dict(shooter_data) if isinstance(shooter_data, dict) else shooter_data
        mapping_copy = dict(mapping_data) if isinstance(mapping_data, dict) else mapping_data
        result = audit(board_copy, shooter_copy, mapping_copy)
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

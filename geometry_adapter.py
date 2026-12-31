"""Connect verified conveyor positions to solver virtual coordinates."""

from pathlib import Path
import json

from conveyor_geometry import calculate_firing_geometry
from game_state import Shooter

CALIBRATION_FILE = Path("data/conveyor_calibration.json")


def apply_geometry(
    shooter,
    screen_center,
    segment,
    image_size,
    position_verified=False,
):
    if not isinstance(shooter, Shooter):
        raise TypeError("shooter must be a Shooter instance")
    if not isinstance(segment, str):
        raise TypeError("segment must be a string")
    if not isinstance(screen_center, (list, tuple)) or len(screen_center) != 2:
        raise TypeError("screen_center must be a sequence of two numbers")
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in screen_center):
        raise TypeError("screen_center must be a sequence of two numbers")
    if not isinstance(image_size, (list, tuple)) or len(image_size) != 2:
        raise TypeError("image_size must be a sequence of two numbers")
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in image_size):
        raise TypeError("image_size must be a sequence of two numbers")
    if position_verified is not True:
        raise ValueError("Conveyor position must be explicitly verified")

    result = calculate_firing_geometry(
        screen_center=screen_center,
        segment=segment,
        image_size=image_size,
        position_verified=True,
    )

    shooter.x, shooter.y = result["origin"]
    shooter.direction = result["direction"]
    shooter.screen_center = tuple(screen_center)
    shooter.screen_center_verified = True

    # Geometry alone never grants gameplay access.
    shooter.accessible = False

    # Explicit advisory / safety flags: never claim verification or enable taps.
    # Reaffirm even though calculate_firing_geometry already sets them.
    result["game_taps_enabled"] = False
    result["gameplay_verified"] = False
    result["live_execution_allowed"] = False

    return result


def run_tests():
    data = json.loads(CALIBRATION_FILE.read_text())
    image_size = tuple(data["image_size"])

    assert data.get("verified_by_user") is True

    print("SLIME AI — SOLVER GEOMETRY ADAPTER")
    print("=" * 42)

    for item in data["shooters"]:
        shooter = Shooter(
            id=item["id"],
            color="test",
            ammo=10,
        )

        result = apply_geometry(
            shooter,
            item["center"],
            item["segment"],
            image_size,
            position_verified=True,
        )

        assert shooter.direction == data["directions"][item["segment"]]
        assert (shooter.x, shooter.y) == result["origin"]
        assert shooter.screen_center_verified is True
        assert shooter.accessible is False

        print(
            f"[PASS] {shooter.id}: "
            f"{shooter.direction}, "
            f"origin=({shooter.x}, {shooter.y}), "
            f"first={result['first_board_cell']}"
        )

    print("\n8/8 adapter tests passed.")
    print("Shooter access remains disabled.")
    print("No game actions performed.")


if __name__ == "__main__":
    run_tests()


def apply_geometry_report(
    shooter,
    screen_center,
    segment,
    image_size,
    position_verified=False,
):
    """Non-breaking advisory report wrapper around apply_geometry.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing return contract. Offline/advisory
    only. The underlying function may mutate the Shooter object (as documented);
    the wrapper itself adds no additional mutation. Always includes
    game_taps_enabled=False, live_execution_allowed=False, and gameplay_verified=False.
    Never enables gameplay taps.
    """
    try:
        result = apply_geometry(
            shooter, screen_center, segment, image_size, position_verified
        )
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

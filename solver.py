from dataclasses import dataclass
from game_state import GameState, DIRECTIONS


@dataclass
class ShotResult:
    fired: bool
    removed: bool
    position: tuple = None
    reason: str = ""
    live_execution_allowed: bool = False
    gameplay_verified: bool = False


def simulate_shot(state, shooter_id):
    if not isinstance(state, GameState):
        raise TypeError("Expected a GameState")
    if type(shooter_id) is bool or not isinstance(shooter_id, str) or not shooter_id.strip():
        raise TypeError("shooter_id must be a non-empty string")

    shooter = state.shooters.get(shooter_id)

    if shooter is None:
        return ShotResult(False, False, reason="Unknown shooter")

    # Fail closed on malformed ammunition (bool is a subclass of int).
    if shooter.ammo is None:
        return ShotResult(False, False, reason="Ammunition is unknown")
    if type(shooter.ammo) is not int or shooter.ammo < 0:
        return ShotResult(False, False, reason="Invalid ammunition")
    if shooter.ammo <= 0:
        return ShotResult(False, False, reason="No ammunition")

    if shooter.direction not in DIRECTIONS:
        return ShotResult(False, False, reason="Invalid direction")

    # Colour must be a non-empty string when the shooter is revealed.
    if shooter.revealed:
        if not isinstance(shooter.color, str) or not shooter.color.strip():
            return ShotResult(False, False, reason="Invalid colour")

    dx, dy = DIRECTIONS[shooter.direction]

    x = shooter.x + dx
    y = shooter.y + dy

    # Check pixels in the shooter's facing direction.
    # Empty cells allow the shot to pass through.
    while 0 <= x < state.width and 0 <= y < state.height:

        pixel = state.pixel_at(x, y)

        if pixel is not None:
            # The first occupied pixel blocks everything behind it.
            if pixel == shooter.color:
                state.board[y][x] = None
                shooter.ammo -= 1

                return ShotResult(
                    True, True, (x, y), "Matching pixel removed"
                )

            return ShotResult(
                False, False, (x, y), "Blocked by another colour"
            )

        x += dx
        y += dy

    return ShotResult(False, False, reason="No reachable pixel")


def test_simulator():
    # Test 1: A matching pixel is reached through an empty cell.
    state = GameState(
        board=[
            [None, "red", None],
            [None, None, None],
            [None, None, None],
        ],
        shooters={}
    )

    from game_state import Shooter

    state.shooters["R1"] = Shooter(
        "R1", "red", 5, "right", -1, 0
    )

    result = simulate_shot(state, "R1")

    assert result.removed
    assert result.position == (1, 0)
    assert state.shooters["R1"].ammo == 4
    assert result.live_execution_allowed is False
    assert result.gameplay_verified is False

    print("Test 1 passed: matching pixel removed.")

    # Test 2: A different colour blocks the shot.
    state = GameState(
        board=[
            ["blue", "red", None],
        ],
        shooters={
            "R1": Shooter("R1", "red", 5, "right", -1, 0)
        }
    )

    result = simulate_shot(state, "R1")

    assert not result.removed
    assert state.board[0][1] == "red"
    assert state.shooters["R1"].ammo == 5

    print("Test 2 passed: blocking works.")

    # Test 3: A second shot can reach a newly exposed pixel.
    state = GameState(
        board=[
            ["red", "red"],
        ],
        shooters={
            "R1": Shooter("R1", "red", 5, "right", -1, 0)
        }
    )

    first = simulate_shot(state, "R1")
    second = simulate_shot(state, "R1")

    assert first.removed and second.removed
    assert state.board == [[None, None]]
    assert state.shooters["R1"].ammo == 3

    print("Test 3 passed: successive shots work.")
    print("All simulator tests passed.")


if __name__ == "__main__":
    test_simulator()

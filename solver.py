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
    game_taps_enabled: bool = False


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
    x, y = shooter.x, shooter.y

    while True:
        x += dx
        y += dy

        if not (0 <= y < len(state.board) and 0 <= x < len(state.board[0])):
            return ShotResult(False, False, reason="Shot left the board")

        cell = state.board[y][x]

        if cell is None:
            continue

        if cell == shooter.color:
            state.board[y][x] = None
            shooter.ammo -= 1
            return ShotResult(True, True, position=(x, y))

        return ShotResult(False, False, position=(x, y), reason="Blocked by different colour")


if __name__ == "__main__":
    from game_state import Shooter

    state = GameState(
        board=[[None, "red", None]],
        shooters={"R1": Shooter("R1", "red", 5, "right", -1, 0)},
    )
    result = simulate_shot(state, "R1")
    assert result.fired and result.removed
    assert result.position == (1, 0)
    assert state.board[0][1] is None
    assert state.shooters["R1"].ammo == 4
    assert result.live_execution_allowed is False
    assert result.gameplay_verified is False
    assert result.game_taps_enabled is False
    print("Shot simulation self-check passed.")

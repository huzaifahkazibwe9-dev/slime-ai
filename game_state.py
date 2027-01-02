from dataclasses import dataclass, field
from typing import Optional
import math
import time

CONVEYOR_LIMIT = 5
STORAGE_LIMIT = 5
LIFE_INTERVAL = 30 * 60

DIRECTIONS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}


@dataclass
class Shooter:
    id: str
    color: Optional[str]
    ammo: Optional[int]
    direction: str = "up"
    x: int = 0
    y: int = 0
    group_id: Optional[str] = None
    rotation_progress: float = 0.0
    accessible: bool = False
    bonded_ids: list = field(default_factory=list)
    revealed: bool = True
    screen_center: Optional[tuple] = None
    screen_box: Optional[tuple] = None
    screen_center_verified: bool = False
    panel_center: Optional[tuple] = None
    panel_box: Optional[tuple] = None

    def valid(self):
        # Reject empty or whitespace-only IDs.
        if not isinstance(self.id, str) or not self.id.strip():
            return False

        # bool is a subclass of int in Python; reject it as malformed ammo.
        if self.ammo is not None and type(self.ammo) is not int:
            return False
        if self.ammo is not None and self.ammo < 0:
            return False

        if self.direction not in DIRECTIONS:
            return False

        if (
            isinstance(self.rotation_progress, bool)
            or not isinstance(self.rotation_progress, (int, float))
            or not 0.0 <= self.rotation_progress < 1.0
            or not math.isfinite(self.rotation_progress)
        ):
            return False

        if self.revealed:
            if self.color is None or self.ammo is None:
                return False
            # Reject empty or whitespace-only colour when revealed.
            if not isinstance(self.color, str) or not self.color.strip():
                return False

        if self.id in self.bonded_ids:
            return False

        if len(self.bonded_ids) != len(set(self.bonded_ids)):
            return False

        return True


@dataclass
class LifeState:
    lives: int
    last_regeneration: float
    maximum: Optional[int] = None

    def available(self):
        if self.maximum is not None:
            return min(self.lives, self.maximum)
        return self.lives

    def update(self, now=None):
        now = time.time() if now is None else now

        # Reject non-finite timestamps or non-finite last_regeneration; leave state unchanged.
        if (
            not isinstance(now, (int, float))
            or not math.isfinite(now)
            or not isinstance(self.last_regeneration, (int, float))
            or not math.isfinite(self.last_regeneration)
        ):
            return self.lives

        if self.maximum is not None and self.lives >= self.maximum:
            return self.lives

        elapsed = max(0, now - self.last_regeneration)
        gained = int(elapsed // LIFE_INTERVAL)

        if gained:
            self.lives += gained

            if self.maximum is not None:
                self.lives = min(self.lives, self.maximum)

            self.last_regeneration += gained * LIFE_INTERVAL

        return self.lives

    def seconds_until_next(self, now=None):
        now = time.time() if now is None else now

        # Non-finite now or last_regeneration → report 0 (no reliable next time).
        if (
            not isinstance(now, (int, float))
            or not math.isfinite(now)
            or not isinstance(self.last_regeneration, (int, float))
            or not math.isfinite(self.last_regeneration)
        ):
            return 0

        if self.maximum is not None and self.lives >= self.maximum:
            return 0

        elapsed = max(0, now - self.last_regeneration)
        return max(0, LIFE_INTERVAL - int(elapsed % LIFE_INTERVAL))


    def available_report(self):
        """Non-breaking advisory report for available."""
        try:
            result = self.available()
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def seconds_until_next_report(self, now=None):
        """Non-breaking advisory report for seconds_until_next."""
        try:
            result = self.seconds_until_next(now)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def update_report(self, now=None):
        """Non-breaking advisory report for update.

        Calls the underlying update (which may mutate lives/last_regeneration
        only on valid finite timestamps and when regeneration is due).
        Returns the post-update lives count.
        """
        try:
            result = self.update(now)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }


@dataclass
class GameState:
    board: list
    shooters: dict = field(default_factory=dict)
    conveyor: list = field(default_factory=list)
    storage: list = field(default_factory=list)
    level: Optional[int] = None
    lives: Optional[LifeState] = None

    accelerated_mode: Optional[bool] = None
    rotation_speed: Optional[float] = None
    observed_remaining_shooters: Optional[int] = None

    def __post_init__(self):
        if not isinstance(self.board, list):
            raise TypeError("board must be a list")
        for i, row in enumerate(self.board):
            if not isinstance(row, list):
                raise TypeError(f"board row {i} must be a list")
        if not isinstance(self.shooters, dict):
            raise TypeError("shooters must be a dict")
        for key, value in self.shooters.items():
            if not isinstance(key, str):
                raise TypeError("shooter keys must be strings")
            if not isinstance(value, Shooter):
                raise TypeError(f"shooter {key!r} must be a Shooter instance")
        if not isinstance(self.conveyor, list):
            raise TypeError("conveyor must be a list")
        for entry in self.conveyor:
            if not isinstance(entry, str):
                raise TypeError("conveyor entries must be strings")
        if not isinstance(self.storage, list):
            raise TypeError("storage must be a list")
        for entry in self.storage:
            if not isinstance(entry, str):
                raise TypeError("storage entries must be strings")

    @property
    def height(self):
        return len(self.board)

    @property
    def width(self):
        return len(self.board[0]) if self.board else 0

    @property
    def remaining_pixels(self):
        return sum(
            pixel is not None
            for row in self.board
            for pixel in row
        )

    @property
    def conveyor_free(self):
        return CONVEYOR_LIMIT - len(self.conveyor)

    @property
    def storage_free(self):
        return STORAGE_LIMIT - len(self.storage)

    @property
    def active_circle_count(self):
        return len(self.conveyor) + len(self.storage)

    def pixel_at(self, x, y):
        if 0 <= y < self.height and 0 <= x < self.width:
            return self.board[y][x]
        return None

    def can_add_to_conveyor(self, count=1):
        return count > 0 and count <= self.conveyor_free

    def can_return_from_storage(self, shooter_id):
        return (
            shooter_id in self.storage
            and self.conveyor_free >= 1
        )

    def transfer_from_storage(self, shooter_id):
        if not self.can_return_from_storage(shooter_id):
            return False

        self.storage.remove(shooter_id)
        self.conveyor.append(shooter_id)
        self.shooters[shooter_id].rotation_progress = 0.0

        return True

    def accessible_shooters(self):
        return [
            shooter
            for shooter in self.shooters.values()
            if shooter.accessible
        ]

    def bonded_group(self, shooter_id):
        """Return the full connected bonded component, in stable order."""
        if shooter_id not in self.shooters:
            return []

        pending = [shooter_id]
        visited = set()
        ordered = []

        while pending:
            current = pending.pop(0)
            if current in visited:
                continue
            shooter = self.shooters.get(current)
            if shooter is None:
                return []
            visited.add(current)
            ordered.append(current)
            # Older planner fixtures may use lightweight shooter objects
            # without an explicit bond list; treat those as unbonded singles.
            for member in getattr(shooter, "bonded_ids", ()):
                if member not in self.shooters:
                    return []
                if member not in visited and member not in pending:
                    pending.append(member)
            if len(visited) > 3:
                return []

        return sorted(ordered)

    def bonded_group_id(self, shooter_id):
        """Return one canonical ID for a complete bonded component.

        Explicit group_id values must agree across every member. If none are
        supplied, the lexicographically smallest member is the stable ID.
        """
        members = self.bonded_group(shooter_id)
        if not members:
            return None
        explicit = {
            str(getattr(self.shooters[member], "group_id", None))
            for member in members
            if getattr(self.shooters[member], "group_id", None) is not None
        }
        if len(explicit) > 1:
            return None
        return next(iter(explicit)) if explicit else min(members)

    def can_select_group(self, shooter_id):
        group = self.bonded_group(shooter_id)

        if not group:
            return False

        # Atomic groups are limited to size 3.
        if len(group) > 3:
            return False

        if not self.shooters[shooter_id].accessible:
            return False

        if any(member in self.conveyor or member in self.storage
               for member in group):
            return False

        return self.can_add_to_conveyor(len(group))

    def select_group(self, shooter_id):
        if not self.can_select_group(shooter_id):
            return False

        group = self.bonded_group(shooter_id)

        for member in group:
            self.conveyor.append(member)
            self.shooters[member].accessible = False

        return True


    def transfer_from_storage_report(self, shooter_id):
        """Non-breaking advisory report for transfer_from_storage.

        Calls the underlying method (which mutates storage/conveyor only on success).
        Returns the boolean success flag.
        """
        try:
            result = self.transfer_from_storage(shooter_id)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def select_group_report(self, shooter_id):
        """Non-breaking advisory report for select_group.

        Calls the underlying method (which mutates conveyor and accessible flags only on success).
        Returns the boolean success flag.
        """
        try:
            result = self.select_group(shooter_id)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def validate(self):
        errors = []

        if not self.board:
            errors.append("Board is empty")
        elif any(len(row) != self.width for row in self.board):
            errors.append("Board rows have different widths")
        else:
            # Reject non-string, empty, whitespace-only, or boolean cell values.
            for y, row in enumerate(self.board):
                for x, cell in enumerate(row):
                    if cell is None:
                        continue
                    if not isinstance(cell, str) or not cell.strip() or isinstance(cell, bool):
                        errors.append(
                            f"Invalid board colour label at ({x},{y}): {cell!r}"
                        )

        if len(self.conveyor) > CONVEYOR_LIMIT:
            errors.append("Conveyor capacity exceeded")

        if len(self.storage) > STORAGE_LIMIT:
            errors.append("Storage capacity exceeded")

        for shooter_id, shooter in self.shooters.items():
            if shooter.id != shooter_id:
                errors.append(f"Shooter ID mismatch: {shooter_id}")

            if not shooter.valid():
                errors.append(f"Invalid shooter: {shooter_id}")

            for member in shooter.bonded_ids:
                if member not in self.shooters:
                    errors.append(
                        f"Unknown bonded shooter: {member}"
                    )
                elif shooter_id not in self.shooters[member].bonded_ids:
                    errors.append(
                        f"Asymmetric bond: {shooter_id} and {member}"
                    )

        # Detect oversized bonded components even when bonded_group
        # fail-closes and returns [] for size > 3.
        visited_size = set()
        for start in list(self.shooters):
            if start in visited_size:
                continue
            pending = [start]
            component = []
            while pending:
                current = pending.pop(0)
                if current in visited_size:
                    continue
                shooter = self.shooters.get(current)
                if shooter is None:
                    break
                visited_size.add(current)
                component.append(current)
                for member in getattr(shooter, "bonded_ids", ()):
                    if member in self.shooters and member not in visited_size and member not in pending:
                        pending.append(member)
            if len(component) > 3:
                errors.append(
                    "Bonded group exceeds maximum size of 3: "
                    + ", ".join(sorted(component))
                )
            else:
                explicit_ids = {
                    str(self.shooters[member].group_id)
                    for member in component
                    if self.shooters[member].group_id is not None
                }
                if len(explicit_ids) > 1:
                    errors.append(
                        "Inconsistent group_id values in bonded component: "
                        + ", ".join(sorted(component))
                    )

        occupied = self.conveyor + self.storage

        for shooter_id in occupied:
            if shooter_id not in self.shooters:
                errors.append(f"Unknown shooter: {shooter_id}")

        if len(occupied) != len(set(occupied)):
            errors.append("A shooter occupies multiple positions")

        return errors

    def remaining_pixels_report(self):
        """Non-breaking advisory report for remaining_pixels."""
        try:
            result = self.remaining_pixels
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def pixel_at_report(self, x, y):
        """Non-breaking advisory report for pixel_at."""
        try:
            result = self.pixel_at(x, y)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def can_add_to_conveyor_report(self, count=1):
        """Non-breaking advisory report for can_add_to_conveyor."""
        try:
            result = self.can_add_to_conveyor(count)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def can_return_from_storage_report(self, shooter_id):
        """Non-breaking advisory report for can_return_from_storage."""
        try:
            result = self.can_return_from_storage(shooter_id)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def can_select_group_report(self, shooter_id):
        """Non-breaking advisory report for can_select_group.

        True only for an accessible group that is not already on the
        conveyor or in storage and for which the conveyor has sufficient
        free slots.
        """
        try:
            result = self.can_select_group(shooter_id)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def validate_report(self):
        """Non-breaking advisory report for validate.

        Returns ok=True only when the error list is empty.
        """
        try:
            errors = self.validate()
            return {
                "ok": len(errors) == 0,
                "errors": errors,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "errors": [],
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }



    def conveyor_free_report(self):
        """Non-breaking advisory report for conveyor_free."""
        try:
            result = self.conveyor_free
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def storage_free_report(self):
        """Non-breaking advisory report for storage_free."""
        try:
            result = self.storage_free
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def active_circle_count_report(self):
        """Non-breaking advisory report for active_circle_count."""
        try:
            result = self.active_circle_count
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def accessible_shooters_report(self):
        """Non-breaking advisory report for accessible_shooters.

        Returns the list of accessible Shooter instances (or empty list).
        """
        try:
            result = self.accessible_shooters()
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def bonded_group_report(self, shooter_id):
        """Non-breaking advisory report for bonded_group.

        Returns the stable sorted list of member IDs in the bonded component
        (or empty list if missing/oversized/invalid).
        """
        try:
            result = self.bonded_group(shooter_id)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def bonded_group_id_report(self, shooter_id):
        """Non-breaking advisory report for bonded_group_id.

        Returns the canonical group ID (explicit or lexicographically smallest
        member) or None if the component is empty/invalid.
        """
        try:
            result = self.bonded_group_id(shooter_id)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }


    def height_report(self):
        """Non-breaking advisory report for the height property.

        Returns a dict with ok, result (or None), error (or None), and explicit
        safety flags. Exceptions from the underlying property surface as ok=False.
        No change to the existing property contract. Offline/advisory only.
        Always includes game_taps_enabled=False, live_execution_allowed=False,
        and gameplay_verified=False. Never enables gameplay taps.
        """
        try:
            result = self.height
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def width_report(self):
        """Non-breaking advisory report for the width property.

        Returns a dict with ok, result (or None), error (or None), and explicit
        safety flags. Exceptions from the underlying property surface as ok=False.
        No change to the existing property contract. Offline/advisory only.
        Always includes game_taps_enabled=False, live_execution_allowed=False,
        and gameplay_verified=False. Never enables gameplay taps.
        """
        try:
            result = self.width
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }


if __name__ == "__main__":
    state = GameState(
        board=[
            ["blue", "blue", "red"],
            ["blue", None, "red"],
            ["green", "green", "red"],
        ],
        shooters={
            "R1": Shooter(
                "R1", "red", 20, "up",
                accessible=True
            )
        },
        conveyor=["R1"],
        level=39,
    )

    print("ENHANCED GAME-STATE ENGINE")
    print("==========================")
    print("Board:", state.width, "x", state.height)
    print("Remaining pixels:", state.remaining_pixels)
    print("Conveyor spaces:", state.conveyor_free)
    print("Storage spaces:", state.storage_free)
    print("Accessible shooters:", len(state.accessible_shooters()))
    print("Validation:", state.validate())

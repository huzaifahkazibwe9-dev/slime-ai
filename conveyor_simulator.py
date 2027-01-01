"""Conservative, event-driven conveyor/storage simulator.

This models known capacity and rotation rules. It does not claim that
its configurable timing is an exact measurement of the live game.
Live gameplay actions are never performed here.
"""
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Shooter:
    shooter_id: str
    group_id: str
    ammo: int
    position: int = 0
    completed_laps: int = 0
    selected: bool = False
    returned: bool = False

    def __post_init__(self):
        if not isinstance(self.shooter_id, str) or not self.shooter_id.strip():
            raise TypeError("Shooter ID must be a non-empty string")
        if not isinstance(self.group_id, str) or not self.group_id.strip():
            raise TypeError("Group ID must be a non-empty string")
        for name, value in (
            ("ammo", self.ammo),
            ("position", self.position),
            ("completed_laps", self.completed_laps),
        ):
            if type(value) is not int:
                raise TypeError(f"{name} must be an integer (bool rejected)")
        if self.ammo < 0:
            raise ValueError("Ammo cannot be negative")
        if self.position < 0:
            raise ValueError("Position cannot be negative")
        if self.completed_laps < 0:
            raise ValueError("Completed laps cannot be negative")
        if not isinstance(self.selected, bool) or not isinstance(self.returned, bool):
            raise TypeError("Selected and returned flags must be booleans")


@dataclass
class SimulatorConfig:
    conveyor_capacity: int = 5
    storage_capacity: int = 5
    ticks_per_lap: int = 5

    def __post_init__(self):
        for name, value in (
            ("conveyor_capacity", self.conveyor_capacity),
            ("storage_capacity", self.storage_capacity),
            ("ticks_per_lap", self.ticks_per_lap),
        ):
            if type(value) is not int:
                raise TypeError(f"{name} must be an integer (bool rejected)")
            if value < 1:
                raise ValueError(f"{name} must be a positive integer")


@dataclass
class ConveyorSimulator:
    shooters: List[Shooter]
    storage_occupied: int = 0
    config: SimulatorConfig = field(default_factory=SimulatorConfig)
    tick_count: int = 0
    failed: bool = False
    failure_reason: str = ""
    events: List[dict] = field(default_factory=list)
    returned_ids: List[str] = field(default_factory=list)

    def __post_init__(self):
        if not isinstance(self.config, SimulatorConfig):
            raise TypeError("config must be a SimulatorConfig")
        if type(self.storage_occupied) is not int:
            raise TypeError("Initial storage occupancy must be an integer (bool rejected)")
        if not 0 <= self.storage_occupied <= self.config.storage_capacity:
            raise ValueError("Initial storage occupancy is out of range")
        if type(self.tick_count) is not int:
            raise TypeError("tick_count must be an integer (bool rejected)")
        if self.tick_count < 0:
            raise ValueError("tick_count must be a non-negative integer")
        if not isinstance(self.failed, bool):
            raise TypeError("failed must be a boolean")
        if not isinstance(self.shooters, list) or any(
            not isinstance(shooter, Shooter) for shooter in self.shooters
        ):
            raise TypeError("shooters must be a list of Shooter records")
        ids = [s.shooter_id for s in self.shooters]
        if len(ids) != len(set(ids)):
            raise ValueError("Shooter IDs must be unique")
        for shooter in self.shooters:
            if shooter.position >= self.config.ticks_per_lap:
                raise ValueError("Shooter position is outside the configured lap")
        active_count = sum(1 for shooter in self.shooters
                           if shooter.selected and not shooter.returned)
        returned_by_group = {}
        selected_by_group = {}
        for shooter in self.shooters:
            if shooter.returned:
                returned_by_group.setdefault(shooter.group_id, []).append(shooter)
            elif shooter.selected:
                selected_by_group.setdefault(shooter.group_id, []).append(shooter)
        for group_id, members in selected_by_group.items():
            total = sum(1 for shooter in self.shooters
                        if shooter.group_id == group_id)
            if len(members) != total:
                raise ValueError("Restored conveyor contains a partial bonded group")
        for group_id, members in returned_by_group.items():
            total = sum(1 for shooter in self.shooters
                        if shooter.group_id == group_id)
            if len(members) != total:
                raise ValueError("Restored storage contains a partial bonded group")
        if active_count > self.config.conveyor_capacity:
            raise ValueError("Restored conveyor exceeds configured capacity")
        if len(returned_by_group) and sum(len(v) for v in returned_by_group.values()) > self.storage_occupied:
            raise ValueError("Returned shooters exceed recorded storage occupancy")
        self.returned_ids = [s.shooter_id for s in self.shooters if s.returned]
        self._by_id = {s.shooter_id: s for s in self.shooters}

    @property
    def active(self):
        return [s for s in self.shooters if s.selected and not s.returned]

    @property
    def conveyor_free(self):
        return self.config.conveyor_capacity - len(self.active)

    @property
    def storage_free(self):
        return self.config.storage_capacity - self.storage_occupied

    def _event(self, event_type, **details):
        item = {"tick": self.tick_count, "event": event_type, **details}
        self.events.append(item)
        return item

    def _fail(self, reason):
        self.failed = True
        self.failure_reason = reason
        self._event("LEVEL_FAILURE", reason=reason)
        return False

    def select_group(self, group_id):
        """Select every member of a bonded group atomically."""
        if not isinstance(group_id, str) or not group_id.strip():
            raise TypeError("group_id must be a non-empty string")
        if self.failed:
            return False

        members = [
            s for s in self.shooters
            if s.group_id == group_id and not s.selected and not s.returned
        ]
        if not members:
            self._event("SELECTION_REJECTED", group_id=group_id,
                        reason="NO_AVAILABLE_GROUP_MEMBERS")
            return False

        if len(members) > self.conveyor_free:
            self._event("SELECTION_REJECTED", group_id=group_id,
                        group_size=len(members),
                        free_slots=self.conveyor_free,
                        reason="INSUFFICIENT_CONVEYOR_SPACE")
            return False

        for shooter in members:
            shooter.selected = True
            shooter.position = 0
            self._event("SHOOTER_ENTERED", shooter_id=shooter.shooter_id,
                        group_id=group_id, position=0)

        return True

    def record_shots(self, shooter_id, shots):
        """Record externally observed/simulated shots; never fires a tap."""
        if not isinstance(shooter_id, str) or not shooter_id.strip():
            raise TypeError("shooter_id must be a non-empty string")
        if (not isinstance(shots, int) or isinstance(shots, bool)
                or shots < 0 or self.failed):
            return False
        shooter = self._by_id.get(shooter_id)
        if shooter is None or not shooter.selected or shooter.returned:
            return False
        if shots > shooter.ammo:
            self._event("SHOT_RECORD_REJECTED", shooter_id=shooter_id,
                        requested=shots, ammo=shooter.ammo)
            return False

        shooter.ammo -= shots
        self._event("AMMO_UPDATED", shooter_id=shooter_id,
                    shots_recorded=shots, ammo_remaining=shooter.ammo)
        if shooter.ammo == 0:
            self._event("SHOOTER_COMPLETED", shooter_id=shooter_id)
        return True

    def tick(self, count=1):
        """Advance the abstract conveyor by a number of rotation steps."""
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            raise ValueError("Tick count must be a non-negative integer")
        if self.failed:
            return False

        for _ in range(count):
            self.tick_count += 1

            # The model processes same-tick arrivals in original shooter input
            # order. This is an explicit simulation policy, not a claim about
            # the live game's internal scheduling order.
            for shooter in list(self.active):
                shooter.position = (
                    shooter.position + 1
                ) % self.config.ticks_per_lap

                self._event("SHOOTER_ROTATED",
                            shooter_id=shooter.shooter_id,
                            position=shooter.position)

                # Reaching position zero represents one complete lap.
                if shooter.position == 0:
                    if shooter.ammo == 0:
                        if self.storage_free <= 0:
                            return self._fail(
                                "COMPLETED_SHOOTER_REACHED_RETURN_POINT "
                                "BUT_STORAGE_IS_FULL"
                            )
                        shooter.returned = True
                        self.storage_occupied += 1
                        self.returned_ids.append(shooter.shooter_id)
                        self._event(
                            "SHOOTER_RETURNED_TO_STORAGE",
                            shooter_id=shooter.shooter_id,
                            storage_occupied=self.storage_occupied,
                            storage_free=self.storage_free,
                        )
                    else:
                        shooter.completed_laps += 1
                        self._event(
                            "SHOOTER_CONTINUES_ROTATING",
                            shooter_id=shooter.shooter_id,
                            laps=shooter.completed_laps,
                            ammo_remaining=shooter.ammo,
                        )
        return not self.failed

    def reactivate_group(self, group_id):
        """Reactivate a fully returned group from storage, simulation only."""
        if not isinstance(group_id, str) or not group_id.strip():
            raise TypeError("group_id must be a non-empty string")
        if self.failed:
            return False

        members = [
            s for s in self.shooters
            if s.group_id == group_id
        ]
        if not members or not all(s.returned for s in members):
            self._event(
                "STORAGE_REACTIVATION_REJECTED",
                group_id=group_id,
                reason="GROUP_NOT_FULLY_RETURNED",
            )
            return False

        count = len(members)
        if self.storage_occupied < count:
            self._event(
                "STORAGE_REACTIVATION_REJECTED",
                group_id=group_id,
                reason="INSUFFICIENT_STORAGE_OCCUPANCY",
            )
            return False

        if count > self.conveyor_free:
            self._event(
                "STORAGE_REACTIVATION_REJECTED",
                group_id=group_id,
                reason="INSUFFICIENT_CONVEYOR_SPACE",
            )
            return False

        # Validate the entire group before changing any member.
        self.storage_occupied -= count
        for shooter in members:
            shooter.returned = False
            shooter.selected = False
            shooter.position = 0
            shooter.completed_laps = 0
            if shooter.shooter_id in self.returned_ids:
                self.returned_ids.remove(shooter.shooter_id)

        self._event(
            "GROUP_REACTIVATED_FROM_STORAGE",
            group_id=group_id,
            members=[s.shooter_id for s in members],
            storage_occupied=self.storage_occupied,
        )
        return True

    def report(self):
        return {
            "simulation_only": True,
            "live_actions_performed": False,
            "live_taps_enabled": False,
            "live_execution_allowed": False,
            "game_taps_enabled": False,
            "gameplay_verified": False,
            "timing_calibrated_to_game": False,
            "tick_count": self.tick_count,
            "ticks_per_lap": self.config.ticks_per_lap,
            "simultaneous_return_order": "shooter_input_order",
            "simultaneous_return_order_calibrated": False,
            "failed": self.failed,
            "failure_reason": self.failure_reason,
            "conveyor_capacity": self.config.conveyor_capacity,
            "conveyor_occupied": len(self.active),
            "conveyor_free": self.conveyor_free,
            "storage_capacity": self.config.storage_capacity,
            "storage_occupied": self.storage_occupied,
            "storage_free": self.storage_free,
            "active_shooters": [
                {
                    "id": s.shooter_id,
                    "group_id": s.group_id,
                    "ammo": s.ammo,
                    "position": s.position,
                    "completed_laps": s.completed_laps,
                }
                for s in self.active
            ],
            "returned_shooters": list(self.returned_ids),
            "events": list(self.events),
        }


def create_simulator(shooter_records, storage_occupied=0, config=None):
    """Build from records; optionally restore already-active conveyor state."""
    if not isinstance(shooter_records, list):
        raise TypeError("shooter_records must be a list of shooter dicts")
    if not all(isinstance(item, dict) for item in shooter_records):
        raise TypeError("shooter_records must contain only dicts")
    if (
        not isinstance(storage_occupied, int)
        or isinstance(storage_occupied, bool)
        or storage_occupied < 0
    ):
        raise TypeError("storage_occupied must be a non-negative integer")
    if config is not None and not isinstance(config, SimulatorConfig):
        raise TypeError("config must be a SimulatorConfig or None")
    shooters = []
    for item in shooter_records:
        shooters.append(
            Shooter(
                shooter_id=item["id"],
                group_id=item.get("group_id", item["id"]),
                ammo=item["ammo"],
                position=item.get("position", 0),
                completed_laps=item.get("completed_laps", 0),
                selected=item.get("selected", False),
                returned=item.get("returned", False),
            )
        )
    return ConveyorSimulator(
        shooters=shooters,
        storage_occupied=storage_occupied,
        config=config or SimulatorConfig(),
    )


def create_simulator_report(shooter_records, storage_occupied=0, config=None):
    """Non-breaking advisory report wrapper around create_simulator.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing ConveyorSimulator return contract
    on success. Offline/advisory only. Does not mutate inputs.
    """
    try:
        result = create_simulator(shooter_records, storage_occupied, config)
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


def select_group_report(simulator, group_id):
    """Non-breaking advisory report wrapper around ConveyorSimulator.select_group.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError from the underlying method surfaces as ok=False.
    No change to the existing method contract. Offline/advisory only.
    Always includes game_taps_enabled=False, live_execution_allowed=False,
    and gameplay_verified=False. Never enables gameplay taps.
    """
    if not isinstance(simulator, ConveyorSimulator):
        return {
            "ok": False,
            "result": None,
            "error": "simulator must be a ConveyorSimulator instance",
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    try:
        result = simulator.select_group(group_id)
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


def record_shots_report(simulator, shooter_id, shots):
    """Non-breaking advisory report wrapper around ConveyorSimulator.record_shots.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError from the underlying method surfaces as ok=False.
    No change to the existing method contract. Offline/advisory only.
    Always includes game_taps_enabled=False, live_execution_allowed=False,
    and gameplay_verified=False. Never enables gameplay taps.
    """
    if not isinstance(simulator, ConveyorSimulator):
        return {
            "ok": False,
            "result": None,
            "error": "simulator must be a ConveyorSimulator instance",
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    try:
        result = simulator.record_shots(shooter_id, shots)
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


def tick_report(simulator, count=1):
    """Non-breaking advisory report wrapper around ConveyorSimulator.tick.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. ValueError from the underlying method surfaces as ok=False.
    No change to the existing method contract. Offline/advisory only.
    Always includes game_taps_enabled=False, live_execution_allowed=False,
    and gameplay_verified=False. Never enables gameplay taps.
    """
    if not isinstance(simulator, ConveyorSimulator):
        return {
            "ok": False,
            "result": None,
            "error": "simulator must be a ConveyorSimulator instance",
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    try:
        result = simulator.tick(count)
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


def reactivate_group_report(simulator, group_id):
    """Non-breaking advisory report wrapper around ConveyorSimulator.reactivate_group.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError from the underlying method surfaces as ok=False.
    No change to the existing method contract. Offline/advisory only.
    Always includes game_taps_enabled=False, live_execution_allowed=False,
    and gameplay_verified=False. Never enables gameplay taps.
    """
    if not isinstance(simulator, ConveyorSimulator):
        return {
            "ok": False,
            "result": None,
            "error": "simulator must be a ConveyorSimulator instance",
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    try:
        result = simulator.reactivate_group(group_id)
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

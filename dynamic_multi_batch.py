"""Build11AE: dynamic board simulation connected to multi-batch scheduling."""
import copy
import time

from game_state import GameState
from bonded_group_simulator import simulate_bonded_group
from execution_engine import run_multi_batch_schedule
from conveyor_simulator import SimulatorConfig
from accessibility_utils import normalize_accessible_ids


def _group_index(state):
    result = {}
    for shooter_id in state.shooters:
        group_id = state.bonded_group_id(shooter_id)
        members = state.bonded_group(shooter_id)
        if group_id is not None and members:
            result[group_id] = min(members)
    return result


def simulate_dynamic_multi_batch(
    state,
    batches,
    config=None,
    allow_storage_reactivation=False,
    accessibility_resolver=None,
):
    """Calculate each group's shots on the evolving board, then validate
    the resulting batches with the conveyor scheduler.
    """
    if not isinstance(state, GameState):
        raise TypeError("Expected a GameState")
    errors = state.validate()
    if errors:
        raise ValueError("Invalid GameState: " + "; ".join(errors))
    if not isinstance(batches, list):
        raise TypeError("batches must be a list")
    if config is not None and not isinstance(config, SimulatorConfig):
        raise TypeError("config must be a SimulatorConfig or None")
    if type(allow_storage_reactivation) is not bool:
        raise TypeError("allow_storage_reactivation must be a bool")
    if accessibility_resolver is not None and not callable(accessibility_resolver):
        raise TypeError("accessibility_resolver must be callable")

    # This build cannot yet model a returned shooter becoming selectable
    # again while also preserving its evolving board and ammunition state.
    if any(
        isinstance(batch, dict) and batch.get("reactivate_groups")
        for batch in batches
    ):
        return {
            "engine": "build11ae_dynamic_multi_batch",
            "status": "SIMULATION_INCOMPLETE",
            "schedule_valid": False,
            "failure": {
                "reason": "DYNAMIC_STORAGE_REACTIVATION_NOT_SUPPORTED",
            },
            "simulation_complete": False,
            "full_level_complete": False,
            "live_level_completion_verified": False,
            "conveyor_timing_calibrated": False,
            "source_state_unchanged": True,
            "source_state_integrity_checked": True,
            "all_known_groups_scheduled": False,
            "unscheduled_group_ids": [],
            "evidence_verified": False,
            "live_execution_allowed": False,
            "gameplay_actions_performed": False,
            "game_taps_enabled": False,
            "gameplay_verified": False,
        }

    config = config or SimulatorConfig()
    performance = {"deepcopy_calls": 0, "deepcopy_seconds": 0.0, "group_simulation_calls": 0, "group_simulation_seconds": 0.0, "board_copy_calls": 0, "board_copy_seconds": 0.0, "scheduler_seconds": 0.0}

    def clone(value):
        started = time.perf_counter()
        result = copy.deepcopy(value)
        performance["deepcopy_calls"] += 1
        performance["deepcopy_seconds"] += time.perf_counter() - started
        return result

    def clone_board(board):
        started = time.perf_counter()
        result = [list(row) for row in board]
        performance["board_copy_calls"] += 1
        performance["board_copy_seconds"] += time.perf_counter() - started
        return result

    original = clone(state)
    working = clone(state)
    group_roots = _group_index(state)
    prepared_batches = []
    group_reports = []
    board_history = []
    failure = None
    scheduled_group_ids = set()

    for batch_index, batch in enumerate(batches):
        if not isinstance(batch, dict):
            failure = {
                "reason": "BATCH_MUST_BE_A_MAPPING",
                "batch": batch_index,
            }
            break

        requested = batch.get("groups", [])
        if not isinstance(requested, list) or not requested:
            failure = {
                "reason": "EMPTY_OR_INVALID_GROUP_LIST",
                "batch": batch_index,
            }
            break

        # Sample accessibility once at batch start. Newly exposed groups
        # cannot become selectable until the next batch boundary.
        batch_accessible = None
        if accessibility_resolver is not None:
            observed = accessibility_resolver(clone(working))
            batch_accessible = normalize_accessible_ids(observed)

        calculated_shots = {}
        batch_group_ids = [str(group_id) for group_id in requested]
        if len(batch_group_ids) != len(set(batch_group_ids)):
            failure = {
                "reason": "DUPLICATE_GROUP_IN_BATCH",
                "batch": batch_index,
            }
            break
        repeated = sorted(set(batch_group_ids) & scheduled_group_ids)
        if repeated:
            failure = {
                "reason": "GROUP_SCHEDULED_MORE_THAN_ONCE",
                "batch": batch_index,
                "group_ids": repeated,
            }
            break

        for group_id in batch_group_ids:
            root = group_roots.get(group_id)
            if root is None:
                failure = {
                    "reason": "UNKNOWN_GROUP_ID",
                    "batch": batch_index,
                    "group_id": group_id,
                }
                break

            # The conveyor scheduler independently checks capacity and
            # batch legality. This isolated copy is used only for board math.
            isolated = clone(working)
            isolated.conveyor = []
            isolated.storage = []
            if batch_accessible is not None:
                group_members = isolated.bonded_group(root)
                if not group_members or not set(group_members).issubset(batch_accessible):
                    failure = {
                        "reason": "GROUP_NOT_ACCESSIBLE_AT_BATCH_START",
                        "batch": batch_index,
                        "group_id": group_id,
                        "required_shooter_ids": group_members,
                        "accessible_shooter_ids": sorted(batch_accessible),
                    }
                    break
                for shooter_id, shooter in isolated.shooters.items():
                    shooter.accessible = str(shooter_id) in batch_accessible

            simulation_started = time.perf_counter()
            group_report = simulate_bonded_group(isolated, root, consume_state=True)
            performance["group_simulation_calls"] += 1
            performance["group_simulation_seconds"] += time.perf_counter() - simulation_started
            if group_report.get("status") != "SIMULATED":
                failure = {
                    "reason": "DYNAMIC_GROUP_SIMULATION_FAILED",
                    "batch": batch_index,
                    "group_id": group_id,
                    "group_status": group_report.get("status"),
                }
                break

            member_shots = {}
            for member in group_report["member_reports"]:
                shooter_id = member["shooter_id"]
                member_shots[shooter_id] = member["shots_attempted"]

            calculated_shots.update(member_shots)
            working.board = clone_board(group_report["final_board"])

            for shooter_id, ammo in group_report["remaining_ammo"].items():
                working.shooters[shooter_id].ammo = ammo
                working.shooters[shooter_id].accessible = False

            group_reports.append({
                "batch": batch_index,
                "group_id": group_id,
                "shooter_ids": list(group_report["shooter_ids"]),
                "shots": member_shots,
                "pixels_removed": group_report["pixels_removed"],
                "remaining_pixels": group_report["remaining_pixels"],
                "dynamic_regions_rebuilt": group_report[
                    "dynamic_regions_rebuilt"
                ],
            })
            board_history.append({
                "after_batch": batch_index,
                "after_group": group_id,
                "remaining_pixels": working.remaining_pixels,
                "board": clone_board(working.board),
            })

        if failure:
            break

        scheduled_group_ids.update(batch_group_ids)
        prepared_batches.append({
            "groups": batch_group_ids,
            "shots": calculated_shots,
            "reactivate_groups": list(
                batch.get("reactivate_groups", [])
            ),
        })

    if failure:
        return {
            "engine": "build11ae_dynamic_multi_batch",
            "status": "SIMULATION_INCOMPLETE",
            "schedule_valid": False,
            "failure": failure,
            "all_known_groups_scheduled": False,
            "unscheduled_group_ids": sorted(set(group_roots) - scheduled_group_ids),
            "simulation_complete": False,
            "full_level_complete": False,
            "live_level_completion_verified": False,
            "conveyor_timing_calibrated": False,
            "group_simulations": group_reports,
            "board_history": board_history,
            "source_state_unchanged": state == original,
            "source_state_integrity_checked": True,
            "evidence_verified": False,
            "live_execution_allowed": False,
            "gameplay_actions_performed": False,
            "game_taps_enabled": False,
            "gameplay_verified": False,
        }

    scheduler_started = time.perf_counter()
    schedule = run_multi_batch_schedule(
        state,
        prepared_batches,
        config=config,
        allow_storage_reactivation=allow_storage_reactivation,
    )
    performance["scheduler_seconds"] = time.perf_counter() - scheduler_started
    performance = {**{key: round(value, 6) if key.endswith("_seconds") else value for key, value in performance.items()}, "timing_clock": "time.perf_counter", "note": "Local simulation profiling only; not gameplay latency."}

    unchanged = state == original
    return {
        "engine": "build11ae_dynamic_multi_batch",
        "performance": performance,
        "status": (
            "SIMULATED"
            if schedule.get("schedule_valid")
            else "SCHEDULE_REJECTED"
        ),
        "schedule_valid": schedule.get("schedule_valid", False),
        "prepared_batches": prepared_batches,
        "scheduler_report": schedule,
        "group_simulations": group_reports,
        "board_history": board_history,
        "initial_pixels": original.remaining_pixels,
        "simulated_remaining_pixels": working.remaining_pixels,
        "simulated_pixels_removed": (
            original.remaining_pixels - working.remaining_pixels
        ),
        "all_known_groups_scheduled": scheduled_group_ids == set(group_roots),
        "unscheduled_group_ids": sorted(set(group_roots) - scheduled_group_ids),
        "simulation_complete": bool(
            schedule.get("schedule_valid")
            and working.remaining_pixels == 0
            and scheduled_group_ids == set(group_roots)
        ),
        "full_level_complete": False,
        "live_level_completion_verified": False,
        "conveyor_timing_calibrated": False,
        "source_state_unchanged": unchanged,
        "source_state_integrity_checked": True,
        "evidence_verified": False,
        "live_execution_allowed": False,
        "gameplay_actions_performed": False,
        "game_taps_enabled": False,
        "gameplay_verified": False,
        "dynamic_accessibility_resolver_used": accessibility_resolver is not None,
        "limitations": [
            "Board shots are calculated from the current simulated board.",
            "Accessibility is sampled once at each batch start; newly exposed groups require a later batch.",
            "Resolver output is an explicit simulation assumption, not verified gameplay evidence.",
            "Conveyor timing remains abstract and uncalibrated.",
            "Storage reactivation remains unverified and disabled by default.",
            "No screenshot observations or live game actions are performed.",
        ],
    }


def simulate_dynamic_multi_batch_report(
    state,
    batches,
    config=None,
    allow_storage_reactivation=False,
    accessibility_resolver=None,
):
    """Non-breaking advisory report wrapper around simulate_dynamic_multi_batch.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing return contract.
    Offline/advisory only. The wrapper itself does not mutate inputs.
    """
    try:
        result = simulate_dynamic_multi_batch(
            state,
            batches,
            config=config,
            allow_storage_reactivation=allow_storage_reactivation,
            accessibility_resolver=accessibility_resolver,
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

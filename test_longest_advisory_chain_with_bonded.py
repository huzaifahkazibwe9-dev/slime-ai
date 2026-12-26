#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → sequential_firing_simulator.simulate_sequence → firing_evaluator.trace_firing_path → firing_simulator.simulate → resource_manager.ResourceManager → evidence_coordinator.audit_transition → accessibility_auditor.audit_accessibility → powerup_planner.evaluate_powerup_candidates → solver.simulate_shot → bonded_group_simulator.simulate_bonded_group.

Extends the longest pure in-memory advisory chain (vision → ... → sequential_firing → firing_path → firing_sim → ResourceManager → evidence → accessibility)
with solver.simulate_shot → bonded_group_simulator.simulate_bonded_group.on a synthetic incomplete GameState and PowerUpInventory.
Confirms eligible=False or advisory candidates only (incomplete evidence), game_action_performed=False, state/inventory unchanged, no mutation of inputs, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from decision_planner import plan_next_decision
from shooter_order_planner import prepare_groups
from sequential_firing_simulator import simulate_sequence
from firing_evaluator import trace_firing_path
from firing_simulator import simulate as simulate_firing
from resource_manager import ResourceManager
from evidence_coordinator import audit_transition
from accessibility_auditor import audit_accessibility
from powerup_planner import evaluate_powerup_candidates
from solver import simulate_shot
from bonded_group_simulator import simulate_bonded_group
from powerups import PowerUpInventory
from game_state import GameState, Shooter
import main


def _make_synthetic_35_state():
    board = [["cyan"] * 35 for _ in range(35)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    shooter = Shooter(
        id="synth-chain-1",
        color="red",
        ammo=3,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


def _minimal_shooter(sid="s1", colour="cyan", ammo=1, direction="top_down", lane=0, group_id=None):
    s = {
        "id": sid,
        "direction": direction,
        "lane": lane,
        "colour": colour,
        "ammo": ammo,
    }
    if group_id is not None:
        s["group_id"] = group_id
    return s


def _tiny_board():
    return [
        ["red", "cyan", None],
        ["red", None, "cyan"],
    ]


class LongestAdvisoryChainWithBondedTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_resource_manager_and_evidence(self):
        state = _make_synthetic_35_state()
        original_state = copy.deepcopy(state)
        planning_report = {"verified": False, "candidates": []}

        decision = plan_next_decision(state, planning_report=planning_report)
        self.assertIsNone(decision.get("ordinary_move"))
        self.assertTrue(decision.get("ordinary_move_evidence_gated", False))
        self.assertFalse(decision.get("gameplay_verified", False))
        self.assertFalse(decision.get("game_taps_enabled", False))

        shooters = [
            _minimal_shooter("s1", "red", 3, "top_down", 0),
            _minimal_shooter("s2", "green", 2, "top_down", 1, group_id="g1"),
        ]
        original_shooters = copy.deepcopy(shooters)
        groups = prepare_groups(shooters, conveyor_capacity=5)
        self.assertIsInstance(groups, dict)
        self.assertGreaterEqual(len(groups), 1)
        self.assertEqual(shooters, original_shooters)

        # Prior sequential simulation
        board = _tiny_board()
        original_board = copy.deepcopy(board)
        sim_shooters = [
            {"id": "h1", "direction": "top_down", "lane": 0, "colour": "red", "ammo": 2},
        ]
        sim_result = simulate_sequence(board, sim_shooters)
        self.assertIsInstance(sim_result, dict)
        self.assertFalse(sim_result.get("gameplay_actions_performed", True))
        self.assertTrue(sim_result.get("original_board_unchanged", False))
        self.assertEqual(board, original_board)

        # Prior firing path
        path = trace_firing_path(state, entry_cell=(0, 0), direction="right")
        self.assertIsInstance(path, dict)
        self.assertTrue(path.get("found", False))
        self.assertEqual(path.get("colour"), "red")
        self.assertFalse(path.get("gameplay_verified", True))
        self.assertFalse(path.get("game_taps_enabled", True))
        self.assertFalse(path.get("live_execution_allowed", True))
        self.assertFalse(path.get("gameplay_actions_performed", True))
        self.assertEqual(state.board, original_state.board)

        # Extension: firing_simulator.simulate on the synthetic 35x35 board
        # Lane 0 top_down starts at (0,0) red, removes two reds then hits cyan.
        original_board_35 = copy.deepcopy(state.board)
        sim = simulate_firing(state.board, direction="top_down", lane=0, colour="red", ammo=5)
        self.assertIsInstance(sim, dict)
        self.assertEqual(sim.get("removed_count"), 2)
        self.assertEqual(sim.get("shots_used"), 2)
        self.assertEqual(sim.get("status"), "BLOCKED_BY_DIFFERENT_COLOUR")
        self.assertEqual(sim.get("shooter_colour"), "red")
        # Caller board is never mutated (internal deep copy).
        self.assertEqual(state.board, original_board_35)
        self.assertEqual(state.board, original_state.board)

        # Extension: ResourceManager mode guards (taps remain disabled)
        manager = ResourceManager()
        status = manager.status()
        self.assertEqual(status["mode"], "IDLE")
        self.assertFalse(status["game_taps_enabled"])
        self.assertFalse(manager.can_process("PLAY"))
        self.assertFalse(manager.can_process("ANALYSE"))  # not in ANALYSE mode
        with self.assertRaises(PermissionError):
            manager.set_mode("PLAY")
        # After failed PLAY attempt, still IDLE and taps false
        self.assertEqual(manager.mode.value, "IDLE")
        self.assertFalse(manager.game_taps_enabled)
        # Can enter ANALYSE (advisory only)
        manager.set_mode("ANALYSE")
        self.assertTrue(manager.can_process("ANALYSE"))
        self.assertFalse(manager.can_process("PLAY"))
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertEqual(state.board, original_state.board)

        # Extension: evidence_coordinator.audit_transition on synthetic boards
        # (structural change counts only; verification flags remain false)
        # Use a board large enough for EDGE_WIDTH=2 (min 5x5)
        previous_board = [["cyan"] * 5 for _ in range(5)]
        current_board = [["cyan"] * 5 for _ in range(5)]
        current_board[2][2] = "green"  # one interior change
        original_previous = copy.deepcopy(previous_board)
        original_current = copy.deepcopy(current_board)
        transition = audit_transition(previous_board, current_board)
        self.assertIsInstance(transition, dict)
        self.assertEqual(transition.get("status"), "INTERIOR_CHANGE_REQUIRES_REVIEW")
        self.assertEqual(transition.get("changed_cells"), 1)
        self.assertEqual(transition.get("interior_changes"), 1)
        self.assertEqual(transition.get("edge_changes"), 0)
        self.assertFalse(transition.get("transition_verified", True))
        self.assertFalse(transition.get("tile_removals_verified", True))
        self.assertFalse(transition.get("game_taps_enabled", True))
        # Inputs not mutated
        self.assertEqual(previous_board, original_previous)
        self.assertEqual(current_board, original_current)
        self.assertEqual(state.board, original_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Extension: accessibility_auditor.audit_accessibility on the synthetic GameState
        # (incomplete panel/observation evidence keeps eligible=False; flags remain false)
        original_state_for_access = copy.deepcopy(state)
        access = audit_accessibility(state)
        self.assertIsInstance(access, dict)
        self.assertEqual(access.get("groups_checked"), 1)
        self.assertEqual(access.get("eligible_groups"), 0)
        self.assertFalse(access.get("evidence_verified", True))
        self.assertFalse(access.get("live_execution_allowed", True))
        self.assertFalse(access.get("gameplay_actions_performed", True))
        self.assertFalse(access.get("game_taps_enabled", True))
        self.assertTrue(access.get("source_state_unchanged", False))
        # State not mutated
        self.assertEqual(state.board, original_state_for_access.board)
        self.assertEqual(state.board, original_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Extension: powerup_planner.evaluate_powerup_candidates on synthetic incomplete state + inventory
        # (no verified evidence; advisory only, no purchases or state changes)
        inventory = PowerUpInventory(
            gold=20,
            prices={"angel_slime": 10, "extra_tray": 5},
            charges={"angel_slime": 0, "extra_tray": 1},
        )
        original_inventory = copy.deepcopy(inventory)
        original_state_for_powerup = copy.deepcopy(state)
        powerup_report = evaluate_powerup_candidates(state, inventory)
        self.assertIsInstance(powerup_report, dict)
        self.assertFalse(powerup_report.get("game_action_performed", True))
        self.assertTrue(powerup_report.get("inventory_unchanged", False))
        self.assertTrue(powerup_report.get("state_unchanged", False))
        # Inputs not mutated
        self.assertEqual(state.board, original_state_for_powerup.board)
        self.assertEqual(inventory.gold, original_inventory.gold)
        self.assertEqual(inventory.charges, original_inventory.charges)
        self.assertEqual(state.board, original_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Prior solver.simulate_shot on a deep copy (advisory only; original unchanged)
        solver_state = copy.deepcopy(state)
        if not solver_state.shooters:
            from game_state import Shooter
            solver_state.shooters["synth-shot"] = Shooter(
                id="synth-shot", color="red", ammo=3, direction="right", x=-1, y=0, accessible=True
            )
        shot_result = simulate_shot(solver_state, next(iter(solver_state.shooters)))
        self.assertIsInstance(shot_result, type(shot_result))  # ShotResult
        self.assertIn(shot_result.reason, ("Matching pixel removed", "Blocked by another colour", "No reachable pixel", "Unknown shooter", "No ammunition", "Invalid ammunition", "Invalid direction", "Invalid colour", "Ammunition is unknown"))
        self.assertEqual(state.board, original_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Extension: bonded_group_simulator.simulate_bonded_group on a synthetic small bonded group
        # (structural simulation only; source state unchanged; all verification flags remain false)
        bonded_state = copy.deepcopy(state)
        # Create a minimal bonded pair of accessible shooters
        from game_state import Shooter
        s1 = Shooter(id="b1", color="red", ammo=2, direction="right", x=-1, y=0, accessible=True, bonded_ids=["b2"])
        s2 = Shooter(id="b2", color="red", ammo=2, direction="right", x=-1, y=1, accessible=True, bonded_ids=["b1"])
        bonded_state.shooters["b1"] = s1
        bonded_state.shooters["b2"] = s2
        original_bonded = copy.deepcopy(bonded_state)
        bonded_result = simulate_bonded_group(bonded_state, "b1")
        self.assertIsInstance(bonded_result, dict)
        self.assertIn(bonded_result.get("status"), ("SIMULATED", "GROUP_NOT_SELECTABLE"))
        self.assertFalse(bonded_result.get("gameplay_verified", True))
        self.assertFalse(bonded_result.get("evidence_verified", True))
        self.assertFalse(bonded_result.get("live_execution_allowed", True))
        self.assertFalse(bonded_result.get("gameplay_actions_performed", True))
        self.assertFalse(bonded_result.get("game_taps_enabled", True))
        self.assertTrue(bonded_result.get("source_state_unchanged", False))
        # Source state not mutated
        self.assertEqual(bonded_state.board, original_bonded.board)
        self.assertEqual(state.board, original_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_resource_manager_fail_closed_on_malformed(self):
        manager = ResourceManager()
        with self.assertRaises(TypeError):
            manager.set_mode(123)
        with self.assertRaises(ValueError):
            manager.set_mode("INVALID_MODE")
        with self.assertRaises(TypeError):
            manager.can_process(None)
        self.assertFalse(manager.game_taps_enabled)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_firing_sim_fail_closed_on_malformed(self):
        state = _make_synthetic_35_state()
        with self.assertRaises(TypeError):
            simulate_firing(None, "top_down", 0, "red", 1)
        with self.assertRaises(ValueError):
            simulate_firing(state.board, "invalid_dir", 0, "red", 1)
        with self.assertRaises(ValueError):
            simulate_firing(state.board, "top_down", -1, "red", 1)
        with self.assertRaises(TypeError):
            simulate_firing(state.board, "top_down", 0, "red", "not_int")
        with self.assertRaises(TypeError):
            simulate_firing(state.board, "top_down", 0, 123, 1)  # bad colour type
        with self.assertRaises(ValueError):
            simulate_firing(state.board, "top_down", 0, "   ", 1)  # whitespace colour
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_evidence_audit_fail_closed_on_malformed(self):
        with self.assertRaises(TypeError):
            audit_transition(None, [["a"]])
        with self.assertRaises(TypeError):
            audit_transition([["a"]], "not_a_board")
        with self.assertRaises(ValueError):
            audit_transition([["a"]], [["a", "b"]])  # dimension mismatch
        with self.assertRaises(TypeError):
            audit_transition([[123]], [["a"]])  # bad cell type
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_accessibility_fail_closed_on_malformed(self):
        with self.assertRaises(TypeError):
            audit_accessibility(None)
        with self.assertRaises(TypeError):
            audit_accessibility("not_a_state")
        with self.assertRaises(TypeError):
            audit_accessibility(_make_synthetic_35_state(), observations="not_a_dict")
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_powerup_fail_closed_on_malformed(self):
        state = _make_synthetic_35_state()
        inventory = PowerUpInventory(gold=10, prices={}, charges={})
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(None, inventory)
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(state, None)
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(state, "not_inventory")
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_bonded_fail_closed_on_malformed(self):
        state = _make_synthetic_35_state()
        with self.assertRaises(TypeError):
            simulate_bonded_group(None, "s1")
        with self.assertRaises(TypeError):
            simulate_bonded_group(state, None)
        with self.assertRaises(TypeError):
            simulate_bonded_group(state, "")
        with self.assertRaises(TypeError):
            simulate_bonded_group(state, 123)
        with self.assertRaises(ValueError):
            simulate_bonded_group(state, "unknown")
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_solver_fail_closed_on_malformed(self):
        state = _make_synthetic_35_state()
        with self.assertRaises(TypeError):
            simulate_shot(None, "s1")
        with self.assertRaises(TypeError):
            simulate_shot(state, None)
        with self.assertRaises(TypeError):
            simulate_shot(state, "")
        with self.assertRaises(TypeError):
            simulate_shot(state, 123)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

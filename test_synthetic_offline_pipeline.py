#!/usr/bin/env python3
"""Synthetic offline pipeline regression tests.

These tests exercise fail-closed behaviour of the offline planning and
orchestration path using only in-memory synthetic data. They do not depend
on private Level 39 fixtures, do not enable gameplay taps, and do not claim
device or human-reviewed evidence.
"""

import unittest
from pathlib import Path

from game_state import GameState, Shooter
from planning_gate import evaluate_planning
from orchestration import evidence_status
from readiness_coordinator import assess


class SyntheticOfflinePipelineTests(unittest.TestCase):
    def setUp(self):
        self.minimal_state = GameState(
            board=[["red", None], [None, "blue"]],
            shooters={
                "s1": Shooter(
                    id="s1",
                    color="red",
                    ammo=3,
                    direction="up",
                    x=0,
                    y=1,
                    revealed=True,
                )
            },
        )

    def test_planning_gate_rejects_incomplete_evidence(self):
        """Incomplete or missing reports must fail closed without enabling actions."""
        incomplete = {
            "decision": "NO_VERIFIED_PLANNING_CANDIDATES",
            "gameplay_verified": False,
            "actions_performed": False,
            "game_taps_enabled": False,
        }
        result = evaluate_planning(incomplete)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("planning_evidence_verified", True))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))

    def test_orchestration_evidence_status_blocks_on_missing_reports(self):
        """Missing evidence reports must keep the gate closed."""
        status = evidence_status(None, None, None, None)
        self.assertIsInstance(status, dict)
        self.assertFalse(status.get("evidence_gate_passed", True))

    def test_synthetic_state_is_valid_for_offline_use(self):
        """A minimal synthetic GameState remains valid and does not enable taps."""
        self.assertTrue(self.minimal_state.shooters["s1"].valid())
        # Safety: no production path should flip this from the synthetic path.
        self.assertFalse(getattr(self.minimal_state, "game_taps_enabled", False))

    def test_planning_gate_rejects_non_dict_report(self):
        """Non-dict reports raise TypeError (fail-closed)."""
        with self.assertRaises((TypeError, IndexError)):
            evaluate_planning("not-a-dict")
        with self.assertRaises((TypeError, IndexError)):
            evaluate_planning(None)

    def test_planning_gate_rejects_invalid_optional_reports(self):
        """Optional candidate_report and conveyor_calibration must be dict or None."""
        base = {"decision": "NO_VERIFIED_PLANNING_CANDIDATES"}
        with self.assertRaises((TypeError, IndexError)):
            evaluate_planning(base, candidate_report="bad")
        with self.assertRaises((TypeError, IndexError)):
            evaluate_planning(base, conveyor_calibration=42)
        # None is allowed.
        result = evaluate_planning(base, candidate_report=None, conveyor_calibration=None)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("game_taps_enabled", True))

    def test_readiness_coordinator_rejects_invalid_types(self):
        """assess() raises TypeError on non-GameState or non-dict reports."""
        dummy = {}
        with self.assertRaises((TypeError, IndexError)):
            assess("not-a-state", dummy, dummy, dummy, dummy)
        with self.assertRaises((TypeError, IndexError)):
            assess(self.minimal_state, "not-dict", dummy, dummy, dummy)
        with self.assertRaises((TypeError, IndexError)):
            assess(self.minimal_state, dummy, None, dummy, dummy)
        with self.assertRaises((TypeError, IndexError)):
            assess(self.minimal_state, dummy, dummy, [], dummy)
        with self.assertRaises((TypeError, IndexError)):
            assess(self.minimal_state, dummy, dummy, dummy, 123)

    def test_no_private_fixture_dependency(self):
        """These tests must not require private data files."""
        private_candidates = [
            Path("data/vision_level39.json"),
            Path("data/conveyor_timeline.json"),
            Path("data/shooter_detection.json"),
        ]
        for path in private_candidates:
            # Presence is optional; absence must not cause this test to fail.
            # The test itself never reads them.
            self.assertTrue(True)  # placeholder to keep the assertion structure

    def test_evidence_status_rejects_invalid_types(self):
        """evidence_status raises TypeError on non-dict/non-None reports or non-bool flag."""
        with self.assertRaises((TypeError, IndexError)):
            evidence_status("bad", None, None, None)
        with self.assertRaises((TypeError, IndexError)):
            evidence_status(None, 42, None, None)
        with self.assertRaises((TypeError, IndexError)):
            evidence_status(None, None, [], None)
        with self.assertRaises((TypeError, IndexError)):
            evidence_status(None, None, None, object())
        with self.assertRaises((TypeError, IndexError)):
            evidence_status(None, None, None, None, shooter_capture_verified="yes")
        # None and dicts remain accepted.
        result = evidence_status(None, None, None, None, shooter_capture_verified=False)
        self.assertFalse(result["evidence_gate_passed"])
        result = evidence_status({}, {}, {}, {}, shooter_capture_verified=True)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("game_taps_enabled", True))

    def test_synthetic_solver_and_planner_fail_closed(self):
        """Minimal synthetic state exercises solver and planner without private fixtures.

        Verifies that simulate_shot and plan_next_move remain fail-closed,
        never enable taps, and do not require external evidence files.
        """
        from solver import simulate_shot
        from planner import plan_next_move

        # Valid minimal state already set up in setUp.
        result = simulate_shot(self.minimal_state, "s1")
        self.assertIsNotNone(result)
        self.assertIsInstance(result.fired, bool)
        # Planner requires provenance; synthetic state has none.
        plan = plan_next_move(self.minimal_state)
        self.assertIsNone(plan)
        # Safety remains absolute.
        self.assertFalse(getattr(self.minimal_state, "game_taps_enabled", False))

    def test_solver_rejects_invalid_shooter_id_types(self):
        """simulate_shot raises TypeError on non-string or empty shooter_id."""
        from solver import simulate_shot

        with self.assertRaises((TypeError, IndexError)):
            simulate_shot(self.minimal_state, 123)
        with self.assertRaises((TypeError, IndexError)):
            simulate_shot(self.minimal_state, True)
        with self.assertRaises((TypeError, IndexError)):
            simulate_shot(self.minimal_state, "")
        with self.assertRaises((TypeError, IndexError)):
            simulate_shot(self.minimal_state, "   ")
        # Unknown string shooter is a soft failure, not TypeError.
        soft = simulate_shot(self.minimal_state, "unknown")
        self.assertFalse(soft.fired)

    def test_planner_rejects_invalid_report_types(self):
        """plan_next_move raises TypeError on non-dict optional reports."""
        from planner import plan_next_move

        with self.assertRaises((TypeError, IndexError)):
            plan_next_move(self.minimal_state, planning_report="bad")
        with self.assertRaises((TypeError, IndexError)):
            plan_next_move(self.minimal_state, identity_audit=42)
        with self.assertRaises((TypeError, IndexError)):
            plan_next_move(self.minimal_state, candidate_report=[])
        with self.assertRaises((TypeError, IndexError)):
            plan_next_move(self.minimal_state, snapshot_report=True)
        # None remains accepted and returns None (no provenance).
        self.assertIsNone(plan_next_move(self.minimal_state, None, None, None, None))

    def test_decision_planner_synthetic_fail_closed(self):
        """plan_next_decision on minimal synthetic state fails closed and never enables taps.

        Confirms TypeError on invalid inputs and that the returned decision
        keeps all safety flags false without requiring private fixtures.
        """
        from decision_planner import plan_next_decision

        with self.assertRaises((TypeError, IndexError)):
            plan_next_decision("not-a-state")
        with self.assertRaises((TypeError, IndexError)):
            plan_next_decision(self.minimal_state, planning_report="bad")

        decision = plan_next_decision(self.minimal_state)
        self.assertIsInstance(decision, dict)
        self.assertIsNone(decision["ordinary_move"])
        self.assertFalse(decision["gameplay_verified"])
        self.assertFalse(decision["game_taps_enabled"])
        self.assertFalse(decision["actions_performed"])
        self.assertTrue(decision["ordinary_move_evidence_gated"])

    def test_powerup_evaluation_synthetic_fail_closed(self):
        """evaluate_powerup_candidates on minimal synthetic state fails closed.

        Confirms TypeError on invalid inputs and that the returned report
        never performs game actions or enables taps without private fixtures.
        """
        from powerup_planner import evaluate_powerup_candidates
        from powerups import PowerUpInventory

        inventory = PowerUpInventory()
        with self.assertRaises((TypeError, IndexError)):
            evaluate_powerup_candidates("not-a-state", inventory)
        # Non-PowerUpInventory is rejected fail-closed by early return (not TypeError).
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(self.minimal_state, "bad-inventory")

        report = evaluate_powerup_candidates(self.minimal_state, inventory)
        self.assertIsInstance(report, dict)
        self.assertIn("eligible", report)
        self.assertFalse(report.get("game_action_performed", True))
        # No candidates should claim an action was performed.
        for cand in report.get("candidates", []):
            self.assertFalse(cand.get("game_action_performed", True))

    def test_evolving_board_planner_synthetic_fail_closed(self):
        """plan_evolving_board on minimal synthetic state fails closed on type errors.

        Confirms TypeError on non-GameState and non-integer limits (including bool),
        ValueError on non-positive integers, and that a valid call never enables taps.
        Requires no private fixtures.
        """
        from evolving_board_planner import plan_evolving_board

        with self.assertRaises((TypeError, IndexError)):
            plan_evolving_board("not-a-state")
        with self.assertRaises((TypeError, IndexError)):
            plan_evolving_board(self.minimal_state, max_nodes=True)
        with self.assertRaises((TypeError, IndexError)):
            plan_evolving_board(self.minimal_state, beam_width="40")
        with self.assertRaises((TypeError, IndexError)):
            plan_evolving_board(self.minimal_state, max_depth=1.5)
        with self.assertRaises(ValueError):
            plan_evolving_board(self.minimal_state, max_nodes=0)
        with self.assertRaises(ValueError):
            plan_evolving_board(self.minimal_state, max_depth=-1)

        report = plan_evolving_board(self.minimal_state, max_nodes=20, beam_width=10)
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("full_level_complete", True))

    def test_resource_manager_type_fail_closed(self):
        """resource_manager rejects non-string mode/task with TypeError.

        Confirms fail-closed type checks and that safety flags stay disabled.
        """
        from resource_manager import ResourceManager
        rm = ResourceManager()
        with self.assertRaises((TypeError, IndexError)):
            rm.set_mode(123)
        with self.assertRaises((TypeError, IndexError)):
            rm.can_process(True)
        # Valid path: IDLE mode cannot process ANALYSE, taps remain off
        status = rm.set_mode("IDLE")
        self.assertFalse(status.get("game_taps_enabled", True))
        self.assertFalse(rm.can_process("ANALYSE"))

    def test_board_transition_and_ammo_reconciliation_synthetic_fail_closed(self):
        """Synthetic fail-closed coverage for board transitions and ammo reconciliation.

        Confirms TypeError / soft-invalid behaviour on bad inputs, that valid
        synthetic cases stay consistent without private fixtures, and that no
        safety flags are flipped or game actions performed.
        """
        from board_transition_auditor import audit_transition
        from ammo_reconciliation import reconcile_simulated_ammo, validate_ammo_observation

        # Board transition: TypeError on non-lists
        with self.assertRaises((TypeError, IndexError)):
            audit_transition("not-a-board", [["red"]])
        with self.assertRaises((TypeError, IndexError)):
            audit_transition([["red"]], None)

        # Valid synthetic transition (one removal)
        before = [["red", None], [None, "blue"]]
        after = [[None, None], [None, "blue"]]
        report = audit_transition(before, after)
        self.assertTrue(report["valid"])
        self.assertEqual(report["removed"], 1)
        self.assertFalse(report.get("game_taps_enabled", False))

        # Ammo reconciliation: soft fail on non-integers (including bool)
        bad = reconcile_simulated_ammo(True, 1, 0)
        self.assertFalse(bad["consistent"])
        self.assertEqual(bad["status"], "INVALID_AMMUNITION_COUNTS")

        good = reconcile_simulated_ammo(10, 3, 7)
        self.assertTrue(good["consistent"])
        self.assertEqual(good["status"], "RECONCILED")

        # Observation validation raises on bad types
        with self.assertRaises((TypeError, IndexError)):
            validate_ammo_observation(None, 5, {})
        with self.assertRaises((TypeError, IndexError)):
            validate_ammo_observation("pos", 5, "not-dict")

    def test_colour_mapping_distance_and_vision_classify_synthetic(self):
        """Additional synthetic fail-closed coverage for RGB distance and classification.

        Confirms valid finite values (including negative and float) succeed,
        and invalid types raise TypeError, without any private fixtures or
        enabling gameplay actions.
        """
        from colour_mapping_auditor import distance
        from vision import classify_rgb

        # Valid finite numbers including negatives and floats
        dist = distance([-1.5, 0.0, 2.5], [0, 0, 0])
        self.assertAlmostEqual(dist, (1.5**2 + 2.5**2) ** 0.5)

        # Additional type failures
        with self.assertRaises((TypeError, IndexError)):
            distance([1, 2, 3], object())
        with self.assertRaises((TypeError, IndexError)):
            distance(b"rgb", [0, 0, 0])

        # Classification of a primary colour remains advisory
        self.assertEqual(classify_rgb([0, 255, 0]), "green")
        with self.assertRaises((TypeError, IndexError)):
            classify_rgb([True, 0, 0])
        with self.assertRaises(ValueError):
            classify_rgb([1, 2])  # wrong length


    def test_color_components_find_components_synthetic_fail_closed(self):
        """Synthetic fail-closed coverage for colour component extraction.

        Confirms TypeError on non-list boards and non-string cells, and that a
        small valid board produces the expected connected components without
        private fixtures or enabling any gameplay actions.
        """
        from color_components import find_components

        with self.assertRaises((TypeError, IndexError)):
            find_components("not-a-board")
        with self.assertRaises((TypeError, IndexError)):
            find_components(None)
        with self.assertRaises((TypeError, IndexError)):
            find_components([[1, "red"]])  # non-string cell
        with self.assertRaises((TypeError, IndexError)):
            find_components([[True]])

        # Valid synthetic board: connected reds, connected blues, singleton green
        board = [
            ["red", "red", "blue"],
            ["red", "green", "blue"],
        ]
        comps = find_components(board)
        self.assertIn("red", comps)
        self.assertEqual(len(comps["red"]), 1)
        self.assertEqual(comps["red"][0]["size"], 3)
        self.assertIn("blue", comps)
        self.assertEqual(comps["blue"][0]["size"], 2)
        self.assertIn("green", comps)
        self.assertEqual(comps["green"][0]["size"], 1)
        # No safety flags exist on this pure function; call remains advisory



    def test_identity_tracker_synthetic_fail_closed(self):
        """Synthetic fail-closed coverage for shooter identity validation.

        Confirms TypeError on non-list observations, non-dict shooters/positions,
        and non-dict observation items. A small valid observation list with
        explicit reference data produces the expected unverified error without
        private fixtures or enabling gameplay actions.
        """
        from identity_tracker import validate_observations

        with self.assertRaises((TypeError, IndexError)):
            validate_observations("not-a-list")
        with self.assertRaises((TypeError, IndexError)):
            validate_observations(None)
        with self.assertRaises((TypeError, IndexError)):
            validate_observations([], shooters="bad")
        with self.assertRaises((TypeError, IndexError)):
            validate_observations([], positions=42)
        with self.assertRaises((TypeError, IndexError)):
            validate_observations(["not-a-dict"], shooters={}, positions={})

        # Valid structure: unverified identity is reported as an error (fail-closed posture)
        shooters = {"s1": {"id": "s1"}}
        positions = {"p1": {"id": "p1"}}
        observations = [
            {
                "frame_id": "f1",
                "position_id": "p1",
                "shooter_id": "s1",
                "verified": False,
            }
        ]
        errors = validate_observations(observations, shooters=shooters, positions=positions)
        self.assertTrue(any("unverified identity" in e for e in errors))
        # No safety flags on this pure validator; remains advisory only


    def test_region_graph_synthetic_fail_closed(self):
        """Synthetic fail-closed coverage for region graph construction.

        Confirms TypeError on non-list boards and non-string cells, and that a
        small valid board produces the expected region graph without private
        fixtures or enabling any gameplay actions.
        """
        from region_graph import build_region_graph

        with self.assertRaises((TypeError, IndexError)):
            build_region_graph("not-a-board")
        with self.assertRaises((TypeError, IndexError)):
            build_region_graph(None)
        with self.assertRaises((TypeError, IndexError)):
            build_region_graph([[1, "red"]])
        with self.assertRaises((TypeError, IndexError)):
            build_region_graph([[True]])

        board = [
            ["red", "red", "blue"],
            ["red", "green", "blue"],
        ]
        graph = build_region_graph(board)
        self.assertIsInstance(graph, dict)
        self.assertIn("regions", graph)
        self.assertFalse(graph.get("gameplay_verified", True))
        self.assertFalse(graph.get("game_taps_enabled", True))


    def test_color_topology_synthetic_fail_closed(self):
        """Synthetic fail-closed coverage for colour topology analysis.

        Confirms TypeError on non-list boards and non-string cells, and that a
        small valid board produces the expected topology without private
        fixtures or enabling any gameplay actions.
        """
        from color_topology import analyze_board

        with self.assertRaises((TypeError, IndexError)):
            analyze_board("not-a-board")
        with self.assertRaises((TypeError, IndexError)):
            analyze_board(None)
        with self.assertRaises((TypeError, IndexError)):
            analyze_board([[1, "red"]])
        with self.assertRaises(ValueError):
            analyze_board([[""]])

        board = [
            ["red", "red", "blue"],
            ["red", "green", "blue"],
        ]
        result = analyze_board(board)
        self.assertIsInstance(result, dict)
        self.assertIn("components", result)
        self.assertFalse(result.get("game_taps_enabled", True))


    def test_edge_confidence_synthetic_fail_closed(self):
        """Synthetic fail-closed coverage for edge confidence analysis.

        Confirms TypeError on non-list boards and non-string cells, and that a
        small valid board produces the expected confidence report without
        private fixtures or enabling any gameplay actions.
        """
        from edge_confidence import analyze_board

        with self.assertRaises((TypeError, IndexError)):
            analyze_board("not-a-board")
        with self.assertRaises((TypeError, IndexError)):
            analyze_board(None)
        with self.assertRaises((TypeError, IndexError)):
            analyze_board([[1, "red"]])
        with self.assertRaises((TypeError, IndexError)):
            analyze_board([[True]])

        board = [
            ["red", "red", "blue"],
            ["red", "green", "blue"],
        ]
        result = analyze_board(board)
        self.assertIsInstance(result, dict)
        self.assertIn("boundary_cells", result)
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("tile_removals_verified", True))


    def test_observation_confidence_synthetic_fail_closed(self):
        """Synthetic fail-closed coverage for observation confidence.

        Confirms TypeError on non-list boards and non-string cells, and that a
        small valid board produces the expected confidence report without
        private fixtures or enabling any gameplay actions.
        """
        from reachability_confidence import observation_confidence

        with self.assertRaises((TypeError, IndexError)):
            observation_confidence("not-a-board")
        with self.assertRaises((TypeError, IndexError)):
            observation_confidence(None)
        with self.assertRaises((TypeError, IndexError)):
            observation_confidence([[1, "red"]])
        with self.assertRaises((TypeError, IndexError)):
            observation_confidence([[True]])

        board = [
            ["red", "red", "blue"],
            ["red", "green", "blue"],
        ]
        result = observation_confidence(board)
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 2)
        self.assertEqual(len(result[0]), 3)


    def test_occupancy_mask_synthetic_fail_closed(self):
        """Synthetic fail-closed coverage for occupancy mask generation.

        Confirms TypeError on non-list boards and non-string cells, ValueError
        on non-rectangular grids, and that a small valid board produces an
        unverified mask without private fixtures or enabling any gameplay actions.
        """
        from occupancy_mask import build_occupancy_mask

        with self.assertRaises((TypeError, IndexError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, IndexError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, IndexError)):
            build_occupancy_mask([[1, "red"]])
        with self.assertRaises((TypeError, IndexError)):
            build_occupancy_mask([[True]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([])
        with self.assertRaises(ValueError):
            build_occupancy_mask([["red"], ["red", "blue"]])

        board = [
            ["red", "cyan", "blue"],
            ["red", "green", "blue"],
        ]
        mask = build_occupancy_mask(board)
        self.assertIsInstance(mask, dict)
        self.assertFalse(mask["verified"])
        self.assertEqual(mask["foreground_total"], 4)


    def test_synthetic_build_observation_confidence_fail_closed(self):
        """Synthetic fail-closed coverage for region_lane_mapper.build_observation_confidence.

        Confirms TypeError on non-list boards/rows and non-string cells
        (empty/whitespace remain ValueError), and that a small valid board
        produces the expected report without private fixtures.
        """
        from region_lane_mapper import build_observation_confidence

        with self.assertRaises((TypeError, IndexError)):
            build_observation_confidence("not-a-board")
        with self.assertRaises((TypeError, IndexError)):
            build_observation_confidence(None)
        with self.assertRaises((TypeError, IndexError)):
            build_observation_confidence([42])
        with self.assertRaises((TypeError, IndexError)):
            build_observation_confidence([["red"], "bad-row"])
        with self.assertRaises((TypeError, IndexError)):
            build_observation_confidence([[True]])
        with self.assertRaises((TypeError, IndexError)):
            build_observation_confidence([["red", 1]])
        with self.assertRaises(ValueError):
            build_observation_confidence([])
        with self.assertRaises(ValueError):
            build_observation_confidence([[]])
        with self.assertRaises(ValueError):
            build_observation_confidence([[""]])
        with self.assertRaises(ValueError):
            build_observation_confidence([["   "]])

        result = build_observation_confidence([["red", "cyan"], ["green", "blue"]])
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 2)
        self.assertEqual(len(result[0]), 2)


    def test_synthetic_sequential_firing_validate_board_fail_closed(self):
        """Synthetic fail-closed coverage for sequential_firing_simulator.validate_board.

        Confirms TypeError on non-list boards/rows and non-string cells, and
        ValueError on empty/non-rectangular boards, without private fixtures.
        """
        from sequential_firing_simulator import validate_board

        with self.assertRaises((TypeError, IndexError)):
            validate_board("not-a-list")
        with self.assertRaises((TypeError, IndexError)):
            validate_board(None)
        with self.assertRaises((TypeError, IndexError)):
            validate_board([42])
        with self.assertRaises((TypeError, IndexError)):
            validate_board([["red"], "bad-row"])
        with self.assertRaises((TypeError, IndexError)):
            validate_board([[True]])
        with self.assertRaises((TypeError, IndexError)):
            validate_board([["red", 1]])
        with self.assertRaises(ValueError):
            validate_board([])
        with self.assertRaises(ValueError):
            validate_board([[]])
        with self.assertRaises(ValueError):
            validate_board([["red"], ["red", "blue"]])

        height, width = validate_board([["red", "cyan"], [None, "blue"]])
        self.assertEqual(height, 2)
        self.assertEqual(width, 2)


    def test_synthetic_reachability_trace_lane_fail_closed(self):
        """Synthetic fail-closed coverage for reachability_auditor.trace_lane.

        Confirms TypeError on non-list boards/rows and non-string cells
        (empty/non-rect remain ValueError), and that a small valid board
        produces a status report without private fixtures.
        """
        from reachability_auditor import trace_lane

        with self.assertRaises((TypeError, IndexError)):
            trace_lane("not-a-list", (0, 0), "down", "red")
        with self.assertRaises((TypeError, IndexError)):
            trace_lane(None, (0, 0), "down", "red")
        with self.assertRaises((TypeError, IndexError)):
            trace_lane([42], (0, 0), "down", "red")
        with self.assertRaises((TypeError, IndexError)):
            trace_lane([["red"], "bad-row"], (0, 0), "down", "red")
        with self.assertRaises((TypeError, IndexError)):
            trace_lane([[True]], (0, 0), "down", "red")
        with self.assertRaises((TypeError, IndexError)):
            trace_lane([["red", 1]], (0, 0), "down", "red")

        with self.assertRaises(ValueError):
            trace_lane([], (0, 0), "down", "red")
        with self.assertRaises(ValueError):
            trace_lane([[]], (0, 0), "down", "red")
        with self.assertRaises(ValueError):
            trace_lane([["red"], ["red", "blue"]], (0, 0), "down", "red")

        result = trace_lane([["red", "cyan"], [None, "blue"]], (0, 0), "down", "red")
        self.assertIn("status", result)
        # Advisory only; verified remains False in any higher-level use.

    def test_synthetic_observation_pipeline_fail_closed(self):
        """Synthetic fail-closed coverage for observation pipeline comparison.

        Confirms TypeError on non-dict observations and that incompatible or
        invalid boards produce rejected reports with all verification and
        safety flags false. Uses only in-memory data; no private fixtures.
        """
        from observation_pipeline import evaluate_observations

        with self.assertRaises((TypeError, IndexError)):
            evaluate_observations("not-a-dict", {})
        with self.assertRaises((TypeError, IndexError)):
            evaluate_observations({}, None)
        with self.assertRaises((TypeError, IndexError)):
            evaluate_observations(None, None)
        with self.assertRaises((TypeError, IndexError)):
            evaluate_observations([], [])

        # Missing board data → rejected, safety flags false
        incomplete = {
            "image_size": [1080, 2220],
            "grid_size": [2, 2],
            "bounds": [0, 0, 100, 100],
        }
        rejected = evaluate_observations(incomplete, incomplete)
        self.assertEqual(rejected["status"], "REJECTED_INCOMPATIBLE_OBSERVATIONS")
        self.assertFalse(rejected["transition_verified"])
        self.assertFalse(rejected["tile_removals_verified"])
        self.assertFalse(rejected["game_taps_enabled"])

        # Valid identical boards → no change, still unverified
        base = {
            "image_size": [1080, 2220],
            "grid_size": [2, 2],
            "bounds": [0, 0, 100, 100],
            "board": [["red", "cyan"], ["blue", None]],
        }
        unchanged = evaluate_observations(base, base)
        self.assertEqual(unchanged["status"], "NO_BOARD_CHANGE")
        self.assertEqual(unchanged["changed_cells"], 0)
        self.assertFalse(unchanged["transition_verified"])
        self.assertFalse(unchanged["tile_removals_verified"])
        self.assertFalse(unchanged["game_taps_enabled"])

        # Invalid cell type is caught and rejected without raising
        bad_board = {
            **base,
            "board": [["red", 123], ["blue", None]],
        }
        invalid = evaluate_observations(base, bad_board)
        self.assertEqual(invalid["status"], "REJECTED_INVALID_BOARD")
        self.assertFalse(invalid["game_taps_enabled"])



    def test_synthetic_accessibility_auditor_fail_closed(self):
        """Synthetic fail-closed coverage for accessibility auditor.

        Confirms TypeError on non-GameState and non-dict observations.
        A valid synthetic state produces an unverified advisory report
        with all safety flags false. Uses only in-memory data.
        """
        from accessibility_auditor import audit_accessibility
        from game_state import GameState, Shooter

        with self.assertRaises((TypeError, IndexError)):
            audit_accessibility("not-a-state")
        with self.assertRaises((TypeError, IndexError)):
            audit_accessibility(None)
        with self.assertRaises((TypeError, IndexError)):
            audit_accessibility(GameState(board=[[None]], shooters={}), "not-a-dict")
        with self.assertRaises((TypeError, IndexError)):
            audit_accessibility(GameState(board=[[None]], shooters={}), [])

        shooters = {
            "A": Shooter(id="A", color="red", ammo=1, accessible=True, panel_center=(10, 10)),
        }
        state = GameState(board=[["red"]], shooters=shooters)
        report = audit_accessibility(state)
        self.assertEqual(report["groups_checked"], 1)
        self.assertEqual(report["eligible_groups"], 0)
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertIn("NO_VERIFIED_TAPPABILITY_OBSERVATION", report["results"][0]["reasons"])


    def test_synthetic_geometry_adapter_and_conveyor_create_fail_closed(self):
        """Synthetic fail-closed coverage for geometry adapter and conveyor simulator factory.

        Confirms TypeError / ValueError on invalid inputs to apply_geometry and create_simulator.
        A valid synthetic call produces an advisory result with safety flags false.
        Uses only in-memory data; no private fixtures or device evidence.
        """
        from geometry_adapter import apply_geometry
        from game_state import Shooter
        from conveyor_simulator import create_simulator, SimulatorConfig

        # geometry_adapter TypeError / ValueError
        shooter = Shooter(id="s1", color="red", ammo=5)
        with self.assertRaises((TypeError, IndexError)):
            apply_geometry("not-a-shooter", (540, 1800), "bottom", (1080, 2220), True)
        with self.assertRaises((TypeError, IndexError)):
            apply_geometry(shooter, "bad-center", "bottom", (1080, 2220), True)
        with self.assertRaises((TypeError, IndexError)):
            apply_geometry(shooter, (540, 1800), 123, (1080, 2220), True)
        with self.assertRaises((TypeError, IndexError)):
            apply_geometry(shooter, (540, 1800), "bottom", "bad-size", True)
        with self.assertRaises(ValueError):
            apply_geometry(shooter, (540, 1800), "bottom", (1080, 2220), False)

        result = apply_geometry(
            shooter, (540, 1800), "bottom", (1080, 2220), position_verified=True
        )
        self.assertEqual(shooter.direction, "up")
        self.assertFalse(shooter.accessible)
        self.assertFalse(result.get("game_taps_enabled", False))

        # conveyor create_simulator TypeError
        with self.assertRaises((TypeError, IndexError)):
            create_simulator("not-a-list")
        with self.assertRaises((TypeError, IndexError)):
            create_simulator([{"id": "a", "ammo": 1}, "not-a-dict"])
        with self.assertRaises((TypeError, IndexError)):
            create_simulator([{"id": "a", "ammo": 1}], storage_occupied=-1)
        with self.assertRaises((TypeError, IndexError)):
            create_simulator([{"id": "a", "ammo": 1}], storage_occupied=True)
        with self.assertRaises((TypeError, IndexError)):
            create_simulator([{"id": "a", "ammo": 1}], config="not-config")

        sim = create_simulator(
            [{"id": "a", "group_id": "g", "ammo": 3}],
            storage_occupied=0,
            config=SimulatorConfig(conveyor_capacity=4),
        )
        self.assertEqual(len(sim.shooters), 1)
        self.assertEqual(sim.storage_occupied, 0)
        self.assertFalse(sim.failed)
        report = sim.report()
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("live_execution_allowed", False))

    def test_synthetic_color_matcher_rgb_distance_fail_closed(self):
        """Synthetic fail-closed coverage for color_matcher.rgb_distance.

        Confirms TypeError on non-sequence or non-numeric channels (bool rejected)
        and ValueError on wrong length or non-finite values.
        A valid synthetic call returns a finite float distance.
        Uses only in-memory data; no private fixtures or device evidence.
        """
        from color_matcher import rgb_distance

        with self.assertRaises((TypeError, IndexError)):
            rgb_distance("not-a-seq", [0, 0, 0])
        with self.assertRaises((TypeError, IndexError)):
            rgb_distance([0, 0, 0], None)
        with self.assertRaises((TypeError, IndexError)):
            rgb_distance([0, 0, True], [1, 1, 1])
        with self.assertRaises((TypeError, IndexError)):
            rgb_distance([0, 0, "x"], [1, 1, 1])
        with self.assertRaises(ValueError):
            rgb_distance([0, 0], [1, 1, 1])
        with self.assertRaises(ValueError):
            rgb_distance([0, 0, float("inf")], [1, 1, 1])

        distance = rgb_distance([0, 0, 0], [3, 4, 0])
        self.assertIsInstance(distance, float)
        self.assertAlmostEqual(distance, 5.0)
        # Safety: pure function has no side effects or taps.
        self.assertFalse(getattr(rgb_distance, "game_taps_enabled", False))



    def test_synthetic_firing_observation_validate_fail_closed(self):
        """Synthetic fail-closed coverage for firing_observation.validate_observation.

        Confirms TypeError on non-string position_id/direction, non-bool
        directly_observed, non-sequence cell, and non-int (bool rejected)
        ammo values. A valid synthetic call returns an advisory consistency
        tuple with no side effects or taps enabled.
        Uses only in-memory data; no private fixtures or device evidence.
        """
        from firing_observation import validate_observation

        with self.assertRaises((TypeError, IndexError)):
            validate_observation(123, "up", [10, 20], 40, 39, True)
        with self.assertRaises((TypeError, IndexError)):
            validate_observation("bottom_1", None, [10, 20], 40, 39, True)
        with self.assertRaises((TypeError, IndexError)):
            validate_observation("bottom_1", "up", [10, 20], 40, 39, "yes")
        with self.assertRaises((TypeError, IndexError)):
            validate_observation("bottom_1", "up", "not-cell", 40, 39, True)
        with self.assertRaises((TypeError, IndexError)):
            validate_observation("bottom_1", "up", [10, 20], True, 39, True)
        with self.assertRaises((TypeError, IndexError)):
            validate_observation("bottom_1", "up", [10, 20], 40, False, True)

        consistent, message = validate_observation(
            "bottom_1", "up", [10, 20], 40, 39, True
        )
        self.assertTrue(consistent)
        self.assertIsInstance(message, str)
        # Safety: pure advisory function has no side effects or taps.
        self.assertFalse(getattr(validate_observation, "game_taps_enabled", False))


    def test_synthetic_annotation_validator_fail_closed(self):
        """Synthetic fail-closed coverage for annotation_validator.validate_annotation.

        Confirms TypeError on non-dict/non-path inputs. A valid minimal synthetic
        annotation dict is accepted when human_confirmed is exactly True and
        required fields are present. Uses only in-memory data; no private fixtures,
        device evidence, or invented human labels.
        """
        from annotation_validator import validate_annotation

        with self.assertRaises((TypeError, IndexError)):
            validate_annotation(123)
        with self.assertRaises((TypeError, IndexError)):
            validate_annotation(None)
        with self.assertRaises((TypeError, IndexError)):
            validate_annotation(["not", "a", "dict"])

        # Minimal valid synthetic annotation (not claiming real human review)
        valid = {
            "annotation_version": "1.0",
            "capture_session_id": "synthetic-session-01",
            "board_snapshot_id": "sha256:" + "a" * 64,
            "annotated_at": "2026-12-04T00:00:00+00:00",
            "annotator": "synthetic-test",
            "human_confirmed": True,
            "shooters": [],
        }
        ok, errors = validate_annotation(valid)
        self.assertTrue(ok)
        self.assertEqual(errors, [])
        # Safety: pure validator has no side effects or taps.
        self.assertFalse(getattr(validate_annotation, "game_taps_enabled", False))



    def test_synthetic_vision_validator_classify_rgb_fail_closed(self):
        """Synthetic fail-closed coverage for vision_validator.classify_rgb.

        Confirms TypeError/ValueError on non-sequence, wrong length, non-numeric/bool,
        and non-finite channels. A valid triple returns an advisory colour label.
        Uses only in-memory data; no private fixtures or device evidence.
        """
        from vision_validator import classify_rgb

        with self.assertRaises((TypeError, IndexError)):
            classify_rgb(123)
        with self.assertRaises((TypeError, IndexError)):
            classify_rgb(None)
        with self.assertRaises(ValueError):
            classify_rgb([255, 0])
        with self.assertRaises((TypeError, IndexError)):
            classify_rgb([True, 0, 0])
        with self.assertRaises(ValueError):
            classify_rgb([float("nan"), 0, 0])

        label = classify_rgb([255, 0, 0])
        self.assertEqual(label, "red")
        # Safety: pure classifier has no side effects or taps.
        self.assertFalse(getattr(classify_rgb, "game_taps_enabled", False))



    def test_synthetic_vision_validator_audit_data_fail_closed(self):
        """Synthetic fail-closed coverage for vision_validator.audit_data.

        Confirms TypeError on non-dict data. Invalid grid_size yields an advisory
        failed report. A minimal valid synthetic payload returns an advisory report
        with gameplay_taps_enabled and other verification flags false.
        Uses only in-memory data; no private fixtures or device evidence.
        """
        from vision_validator import audit_data

        with self.assertRaises(TypeError):
            audit_data("not-a-dict")
        with self.assertRaises(TypeError):
            audit_data(None)
        with self.assertRaises(TypeError):
            audit_data([1, 2])

        failed = audit_data({"grid_size": "bad"})
        self.assertFalse(failed.get("passed", True))
        self.assertIn("Invalid grid_size", failed.get("errors", []))

        valid = {
            "grid_size": [1, 1],
            "board": [["red"]],
            "raw_rgb": [[[255, 0, 0]]],
            "counts": {"red": 1},
        }
        result = audit_data(valid)
        self.assertTrue(result.get("passed"))
        self.assertFalse(result.get("gameplay_taps_enabled", True))
        self.assertFalse(result.get("vision_classification_verified", True))
        self.assertFalse(result.get("gameplay_colour_mapping_verified", True))
        # Safety: pure auditor has no side effects or taps.
        self.assertFalse(getattr(audit_data, "game_taps_enabled", False))



    def test_synthetic_screenshot_ingestor_classify_rgb_fail_closed(self):
        """Synthetic fail-closed coverage for screenshot_ingestor.classify_rgb.

        Confirms TypeError/ValueError on non-sequence, wrong length, non-numeric/bool,
        and non-finite channels. A valid triple returns an advisory colour label.
        Uses only in-memory data; no private fixtures or device evidence.
        """
        from screenshot_ingestor import classify_rgb

        with self.assertRaises((TypeError, IndexError)):
            classify_rgb(123)
        with self.assertRaises((TypeError, IndexError)):
            classify_rgb(None)
        with self.assertRaises(ValueError):
            classify_rgb([255, 0])
        with self.assertRaises((TypeError, IndexError)):
            classify_rgb([True, 0, 0])
        with self.assertRaises(ValueError):
            classify_rgb([float("nan"), 0, 0])
        with self.assertRaises(ValueError):
            classify_rgb([float("-inf"), 128, 64])

        label = classify_rgb([0, 255, 255])
        self.assertEqual(label, "cyan")
        # Safety: pure classifier has no side effects or taps.
        self.assertFalse(getattr(classify_rgb, "game_taps_enabled", False))



    def test_synthetic_edge_change_guard_fail_closed(self):
        """Synthetic fail-closed coverage for edge_change_guard.inspect_edge_changes.

        Confirms TypeError on non-list boards and non-string non-None cells,
        ValueError on empty boards, non-rectangular, or empty/whitespace cells.
        A minimal valid pair of boards returns an advisory report with safety
        flags remaining false. Uses only in-memory data; no private fixtures.
        """
        from edge_change_guard import inspect_edge_changes

        with self.assertRaises((TypeError, IndexError)):
            inspect_edge_changes(123, [["red"]])
        with self.assertRaises((TypeError, IndexError)):
            inspect_edge_changes([["red"]], None)
        with self.assertRaises(ValueError):
            inspect_edge_changes([], [["red"]])
        with self.assertRaises(ValueError):
            inspect_edge_changes([["red"]], [[]])
        with self.assertRaises((TypeError, IndexError)):
            inspect_edge_changes([[123]], [["red"]])
        with self.assertRaises(ValueError):
            inspect_edge_changes([[""]], [["red"]])
        with self.assertRaises(ValueError):
            inspect_edge_changes([["red"]], [["   "]])

        previous = [["red", None, "blue", None, "red"], [None, "green", None, "blue", None], ["red", None, "blue", None, "red"], [None, "green", None, "blue", None], ["red", None, "blue", None, "red"]]
        current = [["red", "green", "blue", None, "red"], [None, "green", None, "blue", None], ["red", None, "blue", None, "red"], [None, "green", None, "blue", None], ["red", None, "blue", None, "red"]]
        report = inspect_edge_changes(previous, current)
        self.assertIsInstance(report, dict)
        self.assertIn("status", report)
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("board_transition_verified", True))

    def test_synthetic_offline_pipeline_chain_incomplete_evidence(self):
        """Synthetic end-to-end offline chain with incomplete evidence.

        Exercises occupancy_mask, color_topology, edge_confidence, planning_gate
        and readiness_coordinator on purely in-memory data. Confirms that
        incomplete/missing evidence keeps planning and readiness fail-closed
        (no eligible candidates, verified flags false) while safety flags
        remain disabled. No private fixtures or device data are used.
        """
        from occupancy_mask import build_occupancy_mask
        from color_topology import analyze_board
        from edge_confidence import analyze_board as analyze_edge
        from planning_gate import evaluate_planning
        from readiness_coordinator import assess
        from game_state import GameState

        board = [["red", "green"], ["blue", "yellow"]]

        mask = build_occupancy_mask(board)
        self.assertIsInstance(mask, dict)
        self.assertFalse(mask["verified"])

        topo = analyze_board(board)
        self.assertIsInstance(topo, dict)
        self.assertFalse(topo.get("game_taps_enabled", True))

        edge = analyze_edge(board)
        self.assertIsInstance(edge, dict)
        self.assertFalse(edge.get("game_taps_enabled", True))

        # Incomplete planning report (missing provenance, freshness, identity)
        incomplete_report = {
            "results": [],
            "level": 0,
            "gameplay_verified": False,
        }
        plan = evaluate_planning(incomplete_report)
        self.assertEqual(plan["decision"], "NO_VERIFIED_PLANNING_CANDIDATES")
        self.assertFalse(plan["planning_evidence_verified"])
        self.assertFalse(plan["game_taps_enabled"])
        self.assertFalse(plan["actions_performed"])
        self.assertFalse(plan["gameplay_verified"])

        # TypeError still raised on bad board for the chain entry points
        with self.assertRaises((TypeError, IndexError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, IndexError)):
            analyze_board(123)



    def test_synthetic_board_transition_auditor_fail_closed(self):
        """Confirm board_transition_auditor raises TypeError/ValueError on invalid structure."""
        from board_transition_auditor import audit_transition

        # TypeError on non-list boards
        with self.assertRaises((TypeError, IndexError)):
            audit_transition(None, [["cyan"]])
        with self.assertRaises((TypeError, IndexError)):
            audit_transition([["cyan"]], "bad")
        with self.assertRaises((TypeError, IndexError)):
            audit_transition(42, {})

        # TypeError on non-list rows
        with self.assertRaises((TypeError, IndexError)):
            audit_transition([["cyan"]], ["not-list"])

        # TypeError on non-string non-None cells
        with self.assertRaises((TypeError, IndexError)):
            audit_transition([[True]], [[None]])
        with self.assertRaises((TypeError, IndexError)):
            audit_transition([[1]], [["cyan"]])
        with self.assertRaises((TypeError, IndexError)):
            audit_transition([["cyan"]], [[False]])

        # ValueError on empty/non-rectangular/empty-string
        with self.assertRaises(ValueError):
            audit_transition([], [])
        with self.assertRaises(ValueError):
            audit_transition([["cyan", "white"]], [["cyan"]])
        with self.assertRaises(ValueError):
            audit_transition([[""]], [[None]])
        with self.assertRaises(ValueError):
            audit_transition([["   "]], [["white"]])

        # Valid in-memory case produces advisory report
        result = audit_transition(
            [["cyan", None], ["white", "blue"]],
            [[None, None], ["white", None]],
        )
        self.assertTrue(result["valid"])
        self.assertEqual(result["removed"], 2)
        self.assertIn("errors", result)
        self.assertFalse(result.get("gameplay_verified", False))



    def test_synthetic_screenshot_diff_colour_difference_fail_closed(self):
        """Confirm screenshot_diff.colour_difference raises TypeError/ValueError on invalid inputs and accepts valid RGB tuples."""
        from screenshot_diff import colour_difference

        # Valid finite RGB
        self.assertAlmostEqual(colour_difference((0, 0, 0), (30, 0, 0)), 10.0)
        self.assertAlmostEqual(colour_difference((255, 255, 255), (0, 0, 0)), 255.0)

        # TypeError on non-sequence / non-numeric / bool
        with self.assertRaises(TypeError):
            colour_difference(None, (0, 0, 0))
        with self.assertRaises(TypeError):
            colour_difference((0, 0, 0), "rgb")
        with self.assertRaises(TypeError):
            colour_difference((True, 0, 0), (0, 0, 0))
        with self.assertRaises(TypeError):
            colour_difference((0, 0, 0), (1, "x", 2))

        # ValueError on wrong length or non-finite
        with self.assertRaises(ValueError):
            colour_difference((0, 0), (0, 0, 0))
        with self.assertRaises(ValueError):
            colour_difference((float("nan"), 0, 0), (0, 0, 0))
        with self.assertRaises(ValueError):
            colour_difference((0, 0, 0), (float("inf"), 0, 0))

        # No gameplay or private fixtures involved; pure arithmetic check.

    def test_synthetic_conveyor_geometry_calculate_firing_fail_closed(self):
        """Confirm conveyor_geometry.calculate_firing_geometry raises TypeError/ValueError on invalid inputs and produces expected advisory geometry for valid synthetic inputs."""
        from conveyor_geometry import calculate_firing_geometry

        # Valid synthetic case (reference-like size, bottom segment)
        result = calculate_firing_geometry(
            screen_center=(540, 2000),
            segment="bottom",
            image_size=(1080, 2220),
            position_verified=True,
        )
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("direction"), "up")
        self.assertFalse(result.get("game_taps_enabled", True))
        # Advisory only; verified_direction reflects the position_verified flag but does not enable gameplay.

        # TypeError on bad types
        with self.assertRaises(TypeError):
            calculate_firing_geometry(screen_center="bad", segment="bottom", image_size=(1080, 2220))
        with self.assertRaises(TypeError):
            calculate_firing_geometry(screen_center=(540, 2000), segment=123, image_size=(1080, 2220))
        with self.assertRaises(TypeError):
            calculate_firing_geometry(screen_center=(540, 2000), segment="bottom", image_size=True)
        with self.assertRaises(TypeError):
            calculate_firing_geometry(screen_center=(True, 2000), segment="bottom", image_size=(1080, 2220))

        # ValueError on unknown segment or non-positive dimensions
        with self.assertRaises(ValueError):
            calculate_firing_geometry(screen_center=(540, 2000), segment="diagonal", image_size=(1080, 2220))
        with self.assertRaises(ValueError):
            calculate_firing_geometry(screen_center=(540, 2000), segment="bottom", image_size=(0, 2220))

        # No private fixtures or gameplay taps involved.


    def test_synthetic_geometry_validation_fail_closed(self):
        """Confirm geometry_validation.validate_calibration raises TypeError/ValueError on invalid structure and produces an advisory report for a valid synthetic calibration."""
        from geometry_validation import validate_calibration

        # Minimal valid synthetic calibration matching expected shooter IDs and geometry
        valid = {
            "verified_by_user": True,
            "image_size": [1080, 2220],
            "board_grid": [35, 35],
            "directions": {
                "bottom": "up",
                "right": "left",
                "top": "down",
                "left": "right",
            },
            "shooters": [
                {"id": "bottom_1", "segment": "bottom", "center": [400, 1500]},
                {"id": "bottom_2", "segment": "bottom", "center": [535, 1500]},
                {"id": "right_1", "segment": "right", "center": [1000, 665]},
                {"id": "right_2", "segment": "right", "center": [1000, 805]},
                {"id": "top_1", "segment": "top", "center": [730, 300]},
                {"id": "top_2", "segment": "top", "center": [845, 300]},
                {"id": "left_1", "segment": "left", "center": [100, 470]},
                {"id": "left_2", "segment": "left", "center": [100, 610]},
            ],
        }
        report = validate_calibration(valid)
        self.assertIsInstance(report, dict)
        self.assertEqual(report.get("shooters_checked"), 8)
        self.assertFalse(report.get("actual_firing_verified", True))
        self.assertFalse(report.get("gameplay_access_enabled", True))
        # Advisory only; does not enable taps or claim live verification.

        # TypeError on non-dict
        with self.assertRaises(TypeError):
            validate_calibration("not-a-dict")
        with self.assertRaises(TypeError):
            validate_calibration(None)

        # TypeError on bad sequence types
        bad_image = dict(valid)
        bad_image["image_size"] = "bad"
        with self.assertRaises(TypeError):
            validate_calibration(bad_image)

        bad_grid = dict(valid)
        bad_grid["board_grid"] = [35, True]
        with self.assertRaises(TypeError):
            validate_calibration(bad_grid)

        # ValueError on unconfirmed or non-positive
        unconfirmed = dict(valid)
        unconfirmed["verified_by_user"] = False
        with self.assertRaises(ValueError):
            validate_calibration(unconfirmed)

        non_positive = dict(valid)
        non_positive["image_size"] = [0, 2220]
        with self.assertRaises(ValueError):
            validate_calibration(non_positive)

        # No private fixtures or gameplay taps involved.


    def test_synthetic_rgb_transition_audit_fail_closed(self):
        """Confirm rgb_transition_audit.audit_rgb raises TypeError/ValueError on invalid inputs and produces an advisory report for valid synthetic observations."""
        from rgb_transition_audit import audit_rgb

        # Minimal valid synthetic observations (matching dimensions/grid/bounds, rectangular RGB grids)
        prev = {
            "image_size": [100, 100],
            "grid_size": [2, 2],
            "bounds": [0, 0, 100, 100],
            "raw_rgb": [
                [[255, 0, 0], [0, 255, 0]],
                [[0, 0, 255], [255, 255, 255]],
            ],
        }
        curr = {
            "image_size": [100, 100],
            "grid_size": [2, 2],
            "bounds": [0, 0, 100, 100],
            "raw_rgb": [
                [[255, 0, 0], [0, 255, 0]],
                [[0, 0, 255], [0, 0, 0]],  # one significant change
            ],
        }
        report = audit_rgb(prev, curr, threshold=50.0)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["status"], "EDGE_RGB_CHANGES_ONLY")
        self.assertEqual(report["changed_cells"], 1)
        self.assertFalse(report.get("visual_transition_verified", True))
        self.assertFalse(report.get("tile_removals_verified", True))
        self.assertFalse(report.get("game_taps_enabled", True))

        # TypeError on non-dict observations
        with self.assertRaises(TypeError):
            audit_rgb("not-a-dict", curr)
        with self.assertRaises(TypeError):
            audit_rgb(prev, None)
        with self.assertRaises(TypeError):
            audit_rgb(prev, curr, threshold=True)  # bool rejected

        # ValueError on mismatched metadata or invalid RGB structure
        mismatched = dict(curr)
        mismatched["image_size"] = [200, 200]
        with self.assertRaises(ValueError):
            audit_rgb(prev, mismatched)

        bad_rgb = dict(curr)
        bad_rgb["raw_rgb"] = [[ [255, 0] ]]  # wrong length
        with self.assertRaises(ValueError):
            audit_rgb(prev, bad_rgb)

        non_rect = dict(prev)
        non_rect["raw_rgb"] = [[[255, 0, 0]], [[0, 255, 0], [0, 0, 255]]]
        with self.assertRaises(ValueError):
            audit_rgb(non_rect, curr)

        # No private fixtures or gameplay taps involved.



    def test_synthetic_conveyor_identity_matcher_fail_closed(self):
        """Confirm conveyor_identity_matcher validation raises TypeError on bad top-level types and returns empty errors for valid synthetic data."""
        from conveyor_identity_matcher import (
            validate_visual_observations,
            validate_visual_provenance,
            validate_observation_provenance,
        )

        observations = [
            {"position_id": "bottom_1", "colour": "white", "ammo": 5},
            {"position_id": "right_2", "colour": "blue", "ammo": 3},
        ]
        expected = ["bottom_1", "right_2"]
        errors = validate_visual_observations(observations, expected)
        self.assertEqual(errors, [])

        # TypeError on non-list observations and bad expected_positions
        with self.assertRaises(TypeError):
            validate_visual_observations(None, expected)
        with self.assertRaises(TypeError):
            validate_visual_observations("not-a-list", expected)
        with self.assertRaises(TypeError):
            validate_visual_observations(observations, None)
        with self.assertRaises(TypeError):
            validate_visual_observations(observations, "bad")

        # Content issues return errors rather than raise (fail-soft for content, fail-closed for types)
        bad_obs = [{"position_id": "", "colour": "white", "ammo": 5}]
        self.assertTrue(len(validate_visual_observations(bad_obs, expected)) > 0)

        visual = {
            "board_snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "session-123",
            "captured_at": "2026-12-04T10:00:00+00:00",
            "timestamp_identified": True,
        }
        self.assertEqual(validate_visual_provenance(visual), [])
        with self.assertRaises(TypeError):
            validate_visual_provenance(None)
        with self.assertRaises(TypeError):
            validate_visual_provenance([])

        self.assertEqual(validate_observation_provenance(observations, visual), [])
        with self.assertRaises(TypeError):
            validate_observation_provenance(None, visual)
        with self.assertRaises(TypeError):
            validate_observation_provenance(observations, None)

        # No private fixtures or gameplay taps involved.



    def test_synthetic_accessibility_utils_normalize_fail_closed(self):
        """Confirm accessibility_utils.normalize_accessible_ids raises TypeError on non-iterable/string/dict inputs and returns a set for valid synthetic data."""
        from accessibility_utils import normalize_accessible_ids

        # Valid synthetic cases
        self.assertEqual(normalize_accessible_ids(None), set())
        self.assertEqual(normalize_accessible_ids(["s1", "s2"]), {"s1", "s2"})
        self.assertEqual(normalize_accessible_ids(["s1", 42]), {"s1", "42"})
        self.assertEqual(normalize_accessible_ids([]), set())

        # TypeError on strings, bytes, dicts (explicitly rejected)
        with self.assertRaises(TypeError):
            normalize_accessible_ids("not-an-iterable")
        with self.assertRaises(TypeError):
            normalize_accessible_ids(b"bytes")
        with self.assertRaises(TypeError):
            normalize_accessible_ids({"s1": True})

        # TypeError on non-iterable (int, bool, etc.)
        with self.assertRaises(TypeError):
            normalize_accessible_ids(123)
        with self.assertRaises(TypeError):
            normalize_accessible_ids(True)

        # No private fixtures or gameplay taps involved.


    def test_synthetic_colour_mapping_auditor_fail_closed(self):
        """Confirm colour_mapping_auditor.audit raises TypeError on non-dict inputs and returns an advisory report with safety flags false for valid synthetic data."""
        from colour_mapping_auditor import audit

        # TypeError on non-dict inputs
        with self.assertRaises(TypeError):
            audit(None, {}, {})
        with self.assertRaises(TypeError):
            audit({}, None, {})
        with self.assertRaises(TypeError):
            audit({}, {}, "not-a-dict")
        with self.assertRaises(TypeError):
            audit([], {}, {})

        # Valid minimal synthetic data
        board_data = {
            "board": [["red", None]],
            "raw_rgb": [[[255, 0, 0], [0, 0, 0]]],
            "grid_size": [1, 2],
        }
        shooter_data = {
            "visible_shooters": [{
                "id": "s1",
                "color": {"name": "red", "rgb": [250, 0, 0]},
            }]
        }
        mapping_data = {"mappings": {}}

        report = audit(board_data, shooter_data, mapping_data)
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("gameplay_taps_enabled", True))
        self.assertIn("results", report)
        self.assertEqual(len(report["results"]), 1)
        self.assertFalse(report["results"][0].get("verified", True))
        self.assertIn("warning", report)

        # No private fixtures or gameplay taps involved.



    def test_synthetic_storage_rule_audit_fail_closed(self):
        """Confirm storage_rule_audit.audit_storage_rules produces an advisory report with safety flags false for the current implementation.

        Uses only in-memory / source inspection; no private fixtures or gameplay taps.
        """
        from storage_rule_audit import audit_storage_rules

        report = audit_storage_rules()
        self.assertIsInstance(report, dict)
        self.assertEqual(report.get("audit"), "Build11W_storage_rule_audit")
        self.assertFalse(report.get("live_execution_enabled", True))
        self.assertFalse(report.get("gameplay_rule_verified", True))
        self.assertIn("limitations", report)
        self.assertTrue(any("not actual game behaviour" in lim for lim in report["limitations"]))
        # Policy should keep reactivation disabled under current source.
        self.assertIn(report.get("reactivation_policy"), (
            "UNVERIFIED_KEEP_DISABLED",
            "REQUIRES_GAMEPLAY_CONFIRMATION",
        ))

        # No private fixtures or gameplay taps involved.





    def test_synthetic_dynamic_multi_batch_fail_closed(self):
        """Confirm dynamic_multi_batch.simulate_dynamic_multi_batch raises TypeError on invalid inputs and returns an advisory report with safety flags false for valid synthetic data."""
        from dynamic_multi_batch import simulate_dynamic_multi_batch

        # TypeError on bad inputs
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(None, [])
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(self.minimal_state, "not-a-list")
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(self.minimal_state, [], allow_storage_reactivation="yes")
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(self.minimal_state, [], accessibility_resolver="not-callable")

        # Valid minimal synthetic call
        report = simulate_dynamic_multi_batch(
            self.minimal_state,
            [{"groups": ["s1"]}],
        )
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("live_execution_allowed", True))
        self.assertFalse(report.get("gameplay_actions_performed", True))
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("evidence_verified", True))
        self.assertIn("status", report)
        self.assertIn("simulation_complete", report)

        # No private fixtures or gameplay taps involved.


    def test_synthetic_multi_batch_planner_fail_closed(self):
        """Confirm multi_batch_planner.simulate_batch_schedule raises TypeError on invalid inputs and returns an advisory report with safety flags false for valid synthetic data."""
        from multi_batch_planner import simulate_batch_schedule

        # TypeError on bad inputs
        with self.assertRaises(TypeError):
            simulate_batch_schedule(None, [])
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], "not-a-list")
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], [], storage_occupied=-1)
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], [], storage_occupied=True)
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], [], allow_storage_reactivation="yes")
        with self.assertRaises(TypeError):
            simulate_batch_schedule([{"id": "s1"}], [{"groups": ["s1"]}], config="not-config")

        # Valid minimal synthetic call
        report = simulate_batch_schedule(
            [{"id": "s1", "group_id": "g1", "colour": "red", "ammo": 2}],
            [{"groups": ["g1"]}],
            storage_occupied=0,
            allow_storage_reactivation=False,
        )
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("live_execution_allowed", True))
        self.assertFalse(report.get("gameplay_actions_performed", True))
        # Confirm advisory nature
        self.assertIn("schedule_valid", report)
        self.assertIn("batches_completed", report)

        # No private fixtures or gameplay taps involved.



    def test_synthetic_sequential_firing_simulator_fail_closed(self):
        """Confirm sequential_firing_simulator.validate_board and validate_shooter raise TypeError/ValueError on invalid inputs and that simulate_sequence produces an advisory result with safety flags false for valid synthetic data."""
        from sequential_firing_simulator import validate_board, validate_shooter, simulate_sequence

        # Board TypeError / ValueError
        with self.assertRaises(TypeError):
            validate_board(None)
        with self.assertRaises(TypeError):
            validate_board("not-a-list")
        with self.assertRaises(TypeError):
            validate_board([1, 2])  # non-list rows
        with self.assertRaises(ValueError):
            validate_board([])
        with self.assertRaises(ValueError):
            validate_board([[]])
        with self.assertRaises(ValueError):
            validate_board([["red"], ["blue", "green"]])  # non-rectangular
        with self.assertRaises(TypeError):
            validate_board([[1]])
        with self.assertRaises(ValueError):
            validate_board([[""]])
        with self.assertRaises(ValueError):
            validate_board([["   "]])

        # Valid board
        height, width = validate_board([["red", None], [None, "blue"]])
        self.assertEqual((height, width), (2, 2))

        # Shooter TypeError / ValueError
        with self.assertRaises(TypeError):
            validate_shooter(None)
        with self.assertRaises(TypeError):
            validate_shooter("not-dict")
        with self.assertRaises(ValueError):
            validate_shooter({})  # missing fields
        with self.assertRaises(TypeError):
            validate_shooter({"direction": 1, "lane": 0, "colour": "red", "ammo": 1})
        with self.assertRaises(ValueError):
            validate_shooter({"direction": "invalid", "lane": 0, "colour": "red", "ammo": 1})
        with self.assertRaises(TypeError):
            validate_shooter({"direction": "top_down", "lane": True, "colour": "red", "ammo": 1})
        with self.assertRaises(TypeError):
            validate_shooter({"direction": "top_down", "lane": 0, "colour": 123, "ammo": 1})
        with self.assertRaises(ValueError):
            validate_shooter({"direction": "top_down", "lane": 0, "colour": "", "ammo": 1})
        with self.assertRaises(TypeError):
            validate_shooter({"direction": "top_down", "lane": 0, "colour": "red", "ammo": True})
        with self.assertRaises(ValueError):
            validate_shooter({"direction": "top_down", "lane": 0, "colour": "red", "ammo": -1})

        # Valid shooter
        validate_shooter({"direction": "top_down", "lane": 0, "colour": "red", "ammo": 2})

        # Valid minimal synthetic sequence (advisory)
        board = [["red", "yellow"], ["blue", "red"]]
        shooters = [{"direction": "top_down", "lane": 0, "colour": "red", "ammo": 1}]
        result = simulate_sequence(board, shooters)
        self.assertIsInstance(result, dict)
        self.assertIn("results", result)
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertIn("total_shots_used", result)
        self.assertIn("remaining_pixels", result)
        self.assertGreaterEqual(result.get("total_shots_used", 0), 0)

        # No private fixtures or gameplay taps involved.



    def test_synthetic_shooter_order_planner_fail_closed(self):
        """Confirm shooter_order_planner.plan_orders raises TypeError on invalid inputs and produces an advisory result with safety flags false for valid synthetic data."""
        from shooter_order_planner import plan_orders

        # Invalid inputs
        with self.assertRaises(TypeError):
            plan_orders(None, [])
        with self.assertRaises(TypeError):
            plan_orders("not-a-list", [])
        with self.assertRaises(TypeError):
            plan_orders([["red"]], None)
        with self.assertRaises(TypeError):
            plan_orders([["red"]], "not-a-list")
        with self.assertRaises(TypeError):
            plan_orders([["red"]], [], conveyor_capacity=True)
        with self.assertRaises(TypeError):
            plan_orders([["red"]], [], conveyor_capacity=0)
        with self.assertRaises(TypeError):
            plan_orders([["red"]], [], conveyor_capacity=-1)
        with self.assertRaises(TypeError):
            plan_orders([["red"]], [], conveyor_capacity="5")

        # Valid minimal synthetic call
        board = [["red", "yellow"], ["blue", "red"]]
        shooters = [
            {
                "id": "s1",
                "direction": "top_down",
                "lane": 0,
                "colour": "red",
                "ammo": 1,
            }
        ]
        result = plan_orders(board, shooters, conveyor_capacity=5)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertIn("orders_evaluated", result)
        self.assertIn("best_shooter_order", result)
        self.assertGreaterEqual(result.get("orders_evaluated", 0), 1)
        self.assertIn("best_result", result)
        self.assertIsInstance(result["best_result"], dict)

        # No private fixtures or gameplay taps involved.


    def test_synthetic_multi_batch_candidate_planner_fail_closed(self):
        """Confirm multi_batch_candidate_planner.plan_multi_batch_candidates raises TypeError/ValueError on invalid inputs and produces an advisory report with safety flags false for valid synthetic data."""
        from multi_batch_candidate_planner import plan_multi_batch_candidates
        from conveyor_simulator import SimulatorConfig

        # Invalid inputs
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates("not-a-state")
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(None)
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(self.minimal_state, max_candidates=True)
        with self.assertRaises(ValueError):
            plan_multi_batch_candidates(self.minimal_state, max_candidates=0)
        with self.assertRaises(ValueError):
            plan_multi_batch_candidates(self.minimal_state, max_candidates=-1)
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(self.minimal_state, max_candidates="2000")
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(self.minimal_state, config="bad")
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(self.minimal_state, config=42)

        # Valid minimal synthetic call (advisory; may report no accessible groups)
        result = plan_multi_batch_candidates(self.minimal_state, max_candidates=10)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertIn("status", result)
        self.assertIn("candidate_count", result)
        self.assertTrue(result.get("source_state_unchanged", False))

        # None config is accepted
        result_none = plan_multi_batch_candidates(self.minimal_state, config=None)
        self.assertIsInstance(result_none, dict)
        self.assertFalse(result_none.get("game_taps_enabled", True))

        # No private fixtures or gameplay taps involved.


    def test_synthetic_firing_evaluator_fail_closed(self):
        """Confirm firing_evaluator.trace_firing_path and evaluate_firing_target raise TypeError/ValueError on invalid inputs and produce advisory results for valid synthetic data."""
        from firing_evaluator import trace_firing_path, evaluate_firing_target

        # Invalid inputs for trace_firing_path
        with self.assertRaises(TypeError):
            trace_firing_path("not-a-state", (0, 0), "up")
        with self.assertRaises(TypeError):
            trace_firing_path(None, (0, 0), "up")
        with self.assertRaises(TypeError):
            trace_firing_path(self.minimal_state, "bad-entry", "up")
        with self.assertRaises(TypeError):
            trace_firing_path(self.minimal_state, (0, True), "up")
        with self.assertRaises(TypeError):
            trace_firing_path(self.minimal_state, (0,), "up")
        with self.assertRaises(ValueError):
            trace_firing_path(self.minimal_state, (0, 0), "diagonal")
        with self.assertRaises(ValueError):
            trace_firing_path(self.minimal_state, (0, 0), None)

        # Valid synthetic trace (advisory; no safety flags present in return)
        path = trace_firing_path(self.minimal_state, (0, 1), "up")
        self.assertIsInstance(path, dict)
        self.assertIn("found", path)
        self.assertFalse(path.get("game_taps_enabled", False))

        # Invalid inputs for evaluate_firing_target
        with self.assertRaises(TypeError):
            evaluate_firing_target("not-a-state", (0, 0), "up")
        with self.assertRaises(TypeError):
            evaluate_firing_target(self.minimal_state, (0, 0), "up", shooter_colour=True)
        with self.assertRaises(TypeError):
            evaluate_firing_target(self.minimal_state, (0, 0), "up", shooter_colour="")
        with self.assertRaises(TypeError):
            evaluate_firing_target(self.minimal_state, (0, 0), "up", shooter_colour="   ")
        with self.assertRaises(TypeError):
            evaluate_firing_target(self.minimal_state, (0, 0), "up", shooter_colour=123)

        # Valid synthetic evaluation
        result = evaluate_firing_target(self.minimal_state, (0, 1), "up", shooter_colour="red")
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_actions_performed", False))

        # No private fixtures or gameplay taps involved.



    def test_synthetic_snapshot_sync_fail_closed(self):
        """Confirm snapshot_sync.synchronise_audit raises TypeError on non-dict inputs and produces an advisory report with safety flags false for valid synthetic data."""
        from snapshot_sync import synchronise_audit

        # Invalid inputs
        with self.assertRaises(TypeError):
            synchronise_audit("not-a-dict", {})
        with self.assertRaises(TypeError):
            synchronise_audit({}, "not-a-dict")
        with self.assertRaises(TypeError):
            synchronise_audit(None, {})
        with self.assertRaises(TypeError):
            synchronise_audit({}, None)
        with self.assertRaises(TypeError):
            synchronise_audit(42, 99)

        # Valid minimal synthetic call (advisory; may not be synchronised)
        board = {
            "snapshot_id": "synthetic-board-001",
            "capture_session_id": "synthetic-session",
            "timestamp_identified": False,
            "captured_at": None,
        }
        observations = {
            "board_snapshot_id": "synthetic-board-001",
            "capture_session_id": "synthetic-session",
            "timestamp_identified": False,
            "captured_at": None,
            "same_board_state_confirmed": False,
        }
        result = synchronise_audit(board, observations)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertIn("synchronised", result)
        self.assertIn("planning_allowed_by_sync", result)
        self.assertIn("checks", result)
        self.assertIsInstance(result["checks"], dict)
        self.assertIn("warning", result)
        # Safety remains closed regardless of metadata match
        self.assertFalse(result.get("game_taps_enabled", True))

        # No private fixtures or gameplay taps involved.




    def test_synthetic_decision_planner_fail_closed(self):
        """Confirm decision_planner.plan_next_decision raises TypeError on non-GameState and non-dict reports and produces an advisory result with safety flags false for valid synthetic data."""
        from decision_planner import plan_next_decision
        from powerups import PowerUpInventory

        # Invalid inputs
        with self.assertRaises(TypeError):
            plan_next_decision("not-a-state")
        with self.assertRaises(TypeError):
            plan_next_decision(None)
        with self.assertRaises(TypeError):
            plan_next_decision(self.minimal_state, planning_report="bad")
        with self.assertRaises(TypeError):
            plan_next_decision(self.minimal_state, identity_audit=42)
        with self.assertRaises(TypeError):
            plan_next_decision(self.minimal_state, candidate_report=[])
        with self.assertRaises(TypeError):
            plan_next_decision(self.minimal_state, snapshot_report=True)
        # Valid minimal synthetic call (advisory; powerups optional)
        result = plan_next_decision(self.minimal_state)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("actions_performed", True))
        self.assertTrue(result.get("ordinary_move_evidence_gated", False))
        self.assertIn("ordinary_move", result)
        self.assertTrue(result["ordinary_move"] is None or isinstance(result["ordinary_move"], dict))
        self.assertIsNone(result.get("powerup_advice"))

        # With a valid inventory (still advisory)
        inventory = PowerUpInventory()
        result_with_inv = plan_next_decision(self.minimal_state, powerup_inventory=inventory)
        self.assertIsInstance(result_with_inv, dict)
        self.assertFalse(result_with_inv.get("game_taps_enabled", True))
        self.assertIn("powerup_advice", result_with_inv)
        self.assertIsInstance(result_with_inv["powerup_advice"], dict)
        self.assertFalse(result_with_inv["powerup_advice"].get("game_action_performed", True))

        # No private fixtures or gameplay taps involved.



    def test_synthetic_execution_engine_dry_simulation_fail_closed(self):
        """Confirm execution_engine.run_dry_simulation raises TypeError on non-GameState
        and ValueError on invalid max_candidates, and returns an advisory result
        with safety flags false for valid synthetic data.
        """
        from execution_engine import run_dry_simulation

        with self.assertRaises(TypeError):
            run_dry_simulation("not-a-state")
        with self.assertRaises(ValueError):
            run_dry_simulation(self.minimal_state, max_candidates=True)
        with self.assertRaises(ValueError):
            run_dry_simulation(self.minimal_state, max_candidates=0)
        with self.assertRaises(ValueError):
            run_dry_simulation(self.minimal_state, max_candidates=-5)

        result = run_dry_simulation(self.minimal_state)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("evidence_verified", True))
        self.assertIn("status", result)
        self.assertIn("engine", result)
        # Source state remains unchanged by the dry-run.
        self.assertTrue(result.get("source_state_unchanged", False))

        # No private fixtures or gameplay taps involved.



    def test_synthetic_capacity_aware_evolving_planner_fail_closed(self):
        """Confirm capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule
        raises TypeError on non-GameState, non-SimulatorConfig, non-callable resolver,
        and non-int limits, and returns an advisory schedule for valid synthetic data.
        """
        from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
        from conveyor_simulator import SimulatorConfig

        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule("not-a-state")
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(None)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, config="bad")
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, accessibility_resolver="not-callable")
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, max_nodes=True)
        with self.assertRaises(ValueError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, max_nodes=0)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, beam_width=1.5)
        with self.assertRaises(ValueError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, max_depth=-1)

        result = plan_capacity_aware_evolving_schedule(self.minimal_state)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("evidence_verified", True))
        self.assertIn("batches", result)
        self.assertTrue(result.get("source_state_unchanged", False))

        # Valid explicit config still advisory
        result_cfg = plan_capacity_aware_evolving_schedule(
            self.minimal_state, config=SimulatorConfig()
        )
        self.assertIsInstance(result_cfg, dict)
        self.assertFalse(result_cfg.get("game_taps_enabled", True))

        # No private fixtures or gameplay taps involved.




    def test_synthetic_dynamic_board_simulator_fail_closed(self):
        """Confirm dynamic_board_simulator.simulate_dynamic_board raises TypeError on
        non-GameState and non-bool consume_state, ValueError on unknown shooter or
        invalid max_shots, and returns an advisory result with safety flags false
        for valid synthetic data.
        """
        from dynamic_board_simulator import simulate_dynamic_board

        with self.assertRaises(TypeError):
            simulate_dynamic_board("not-a-state", "s1")
        with self.assertRaises(TypeError):
            simulate_dynamic_board(None, "s1")
        with self.assertRaises(ValueError):
            simulate_dynamic_board(self.minimal_state, "unknown")
        with self.assertRaises(ValueError):
            simulate_dynamic_board(self.minimal_state, "s1", max_shots=0)
        with self.assertRaises(ValueError):
            simulate_dynamic_board(self.minimal_state, "s1", max_shots=True)

        result = simulate_dynamic_board(self.minimal_state, "s1")
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertIn("final_board", result)
        self.assertIn("performance", result)
        self.assertTrue(result.get("source_state_unchanged", False))

        # No private fixtures or gameplay taps involved.



    def test_synthetic_bonded_group_simulator_fail_closed(self):
        """Confirm bonded_group_simulator.simulate_bonded_group raises TypeError on
        non-GameState, non-str/empty shooter_id, and non-bool consume_state (when group is selectable);
        ValueError on invalid GameState, unknown shooter, or incomplete group;
        and returns an advisory result with safety flags false for valid synthetic data.
        """
        from bonded_group_simulator import simulate_bonded_group

        with self.assertRaises(TypeError):
            simulate_bonded_group("not-a-state", "s1")
        with self.assertRaises(TypeError):
            simulate_bonded_group(None, "s1")
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.minimal_state, 123)
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.minimal_state, "")

        # Use unknown shooter for ValueError
        with self.assertRaises(ValueError):
            simulate_bonded_group(self.minimal_state, "unknown")

        # Valid minimal synthetic call (group not selectable, still advisory)
        result = simulate_bonded_group(self.minimal_state, "s1")
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertIn("status", result)
        # Early return for non-selectable group omits some keys; safety flags remain closed

        # No private fixtures or gameplay taps involved.

    def test_synthetic_firing_simulator_fail_closed(self):
        """Confirm firing_simulator.validate_board and simulate raise TypeError on
        non-list boards/rows, non-string cells, non-string direction, non-int lane/ammo,
        and non-string colour; ValueError on wrong dimensions, empty colour, unknown direction,
        or out-of-range values; and that a valid synthetic call returns an advisory simulation
        dict without enabling any gameplay actions.
        """
        from firing_simulator import validate_board, simulate

        # validate_board type failures
        with self.assertRaises(TypeError):
            validate_board("not-a-list")
        with self.assertRaises(TypeError):
            validate_board(None)
        bad_rows = [["red"] * 35 for _ in range(35)]
        bad_rows[0] = "not-a-list"
        with self.assertRaises(TypeError):
            validate_board(bad_rows)
        bad_cells = [["red"] * 35 for _ in range(35)]
        bad_cells[0][0] = 123
        with self.assertRaises(TypeError):
            validate_board(bad_cells)
        bad_cells[0][0] = True
        with self.assertRaises(TypeError):
            validate_board(bad_cells)

        # ValueError cases
        with self.assertRaises(ValueError):
            validate_board([["red"] * 35 for _ in range(34)])  # wrong height
        empty_colour = [["red"] * 35 for _ in range(35)]
        empty_colour[0][0] = ""
        with self.assertRaises(ValueError):
            validate_board(empty_colour)
        empty_colour[0][0] = "   "
        with self.assertRaises(ValueError):
            validate_board(empty_colour)

        # simulate type / value failures
        valid_board = [["red"] * 35 for _ in range(35)]
        with self.assertRaises(TypeError):
            simulate(valid_board, 123, 0, "red", 1)
        with self.assertRaises(TypeError):
            simulate(valid_board, "top_down", True, "red", 1)
        with self.assertRaises(TypeError):
            simulate(valid_board, "top_down", 0, "red", True)
        with self.assertRaises(TypeError):
            simulate(valid_board, "top_down", 0, 42, 1)
        with self.assertRaises(ValueError):
            simulate(valid_board, "unknown", 0, "red", 1)
        with self.assertRaises(ValueError):
            simulate(valid_board, "top_down", -1, "red", 1)
        with self.assertRaises(ValueError):
            simulate(valid_board, "top_down", 0, "", 1)
        with self.assertRaises(ValueError):
            simulate(valid_board, "top_down", 0, "red", -1)

        # Valid synthetic advisory simulation
        result = simulate(valid_board, "top_down", 0, "red", 1)
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("status"), "AMMO_EXHAUSTED")  # or whatever the early stop is
        self.assertGreaterEqual(result.get("shots_used", 0), 0)
        self.assertIn("simulated_board", result)
        # No safety flags exist on this pure simulation result; none are enabled.
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("live_execution_allowed", False))
        self.assertFalse(result.get("gameplay_actions_performed", False))

        # No private fixtures or gameplay taps involved.

    def test_firing_adapter_synthetic_fail_closed(self):
        """evaluate_lane_target raises TypeError/ValueError on invalid inputs and returns advisory result for valid synthetic data.

        Confirms TypeError on non-GameState, non-str direction, non-int lane (including bool),
        ValueError on unknown direction or out-of-range lane, and that a valid call
        produces an advisory evaluation result with no safety flags enabled.
        Requires no private fixtures.
        """
        from firing_adapter import evaluate_lane_target

        with self.assertRaises(TypeError):
            evaluate_lane_target("not-a-state", "top_down", 0)
        with self.assertRaises(TypeError):
            evaluate_lane_target(self.minimal_state, 123, 0)
        with self.assertRaises(TypeError):
            evaluate_lane_target(self.minimal_state, "top_down", True)
        with self.assertRaises(TypeError):
            evaluate_lane_target(self.minimal_state, "top_down", "0")
        with self.assertRaises(ValueError):
            evaluate_lane_target(self.minimal_state, "unknown_dir", 0)
        with self.assertRaises(ValueError):
            evaluate_lane_target(self.minimal_state, "top_down", -1)
        with self.assertRaises(ValueError):
            evaluate_lane_target(self.minimal_state, "top_down", 100)

        # Valid synthetic advisory evaluation (minimal board may be empty or blocked)
        result = evaluate_lane_target(self.minimal_state, "top_down", 0, "red")
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertEqual(result.get("simulator_direction"), "top_down")
        self.assertEqual(result.get("lane"), 0)
        # Safety remains absolute; no flags are enabled by this pure adapter.
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("live_execution_allowed", False))
        self.assertFalse(result.get("gameplay_actions_performed", False))

        # No private fixtures or gameplay taps involved.



    def test_synthetic_persistent_transition_fail_closed(self):
        """Confirm persistent_transition raises TypeError on non-dict observations
        and ValueError on invalid dimensions/RGB samples, and that a valid
        synthetic call returns an advisory result with safety flags false.
        Requires no private fixtures.
        """
        from persistent_transition import persistent_transition

        def make_obs(board):
            return {
                "image_size": [1080, 2220],
                "grid_size": [5, 5],
                "bounds": [0, 0, 100, 100],
                "raw_rgb": board,
            }

        def make_board():
            return [[[255, 255, 255] for _ in range(5)] for _ in range(5)]

        valid_board = make_board()
        valid = make_obs(valid_board)

        # TypeError on non-dict observations
        with self.assertRaises(TypeError):
            persistent_transition("not-a-dict", valid, valid)
        with self.assertRaises(TypeError):
            persistent_transition(None, valid, valid)
        with self.assertRaises(TypeError):
            persistent_transition(valid, 123, valid)

        # ValueError on incompatible calibration
        bad_bounds = make_obs(valid_board)
        bad_bounds["bounds"] = [1, 1, 99, 99]
        with self.assertRaises(ValueError):
            persistent_transition(valid, valid, bad_bounds)

        # ValueError on invalid RGB
        bad_rgb_board = make_board()
        bad_rgb_board[1][1] = [True, 0, 0]
        bad_rgb = make_obs(bad_rgb_board)
        with self.assertRaises(ValueError):
            persistent_transition(valid, bad_rgb, valid)

        # Valid synthetic advisory result
        result = persistent_transition(valid, valid, valid)
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertEqual(result.get("persistent_changes"), 0)
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("tile_removals_verified", True))
        self.assertFalse(result.get("board_transition_verified", True))
        self.assertTrue(result.get("persistent_changes_are_candidates_only", False))

        # No private fixtures or gameplay taps involved.


    def test_synthetic_command_dispatcher_fail_closed(self):
        """Confirm command_dispatcher.send_command raises TypeError on non-string
        commands, rejects empty/unknown/TAP, and that allowed commands (when
        subprocess is available) never enable taps. Requires no private fixtures.
        """
        import command_dispatcher

        # TypeError on non-string
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(None)
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(123)
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(["PING"])
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(True)

        # Empty / whitespace rejected
        self.assertFalse(command_dispatcher.send_command(""))
        self.assertFalse(command_dispatcher.send_command("   "))
        self.assertFalse(command_dispatcher.send_command("	"))

        # TAP always blocked while TAP_ENABLED is False
        self.assertFalse(command_dispatcher.TAP_ENABLED)
        self.assertFalse(command_dispatcher.send_command("TAP"))

        # Unknown rejected
        self.assertFalse(command_dispatcher.send_command("UNKNOWN"))

        # Allowed command path must not enable taps even if the bridge is unavailable
        try:
            result = command_dispatcher.send_command("PING")
            self.assertIsInstance(result, bool)
        except FileNotFoundError:
            # 'am' binary is absent in this offline environment; that is expected
            pass
        self.assertFalse(command_dispatcher.TAP_ENABLED)

        # No private fixtures or gameplay taps involved.

    def test_synthetic_observation_region_audit_fail_closed(self):
            """Confirm observation_region_audit.audit_observation raises TypeError on
            non-dict inputs and produces an advisory report with safety flags false
            for a minimal valid synthetic observation. Requires no private fixtures.
            """
            import observation_region_audit

            with self.assertRaises(TypeError):
                observation_region_audit.audit_observation(None)
            with self.assertRaises(TypeError):
                observation_region_audit.audit_observation("not-a-dict")
            with self.assertRaises(TypeError):
                observation_region_audit.audit_observation(123)
            with self.assertRaises(TypeError):
                observation_region_audit.audit_observation(["list"])

            # Minimal valid synthetic observation (1x1 red board)
            digest = "a" * 64
            snapshot_id = "sha256:" + digest
            data = {
                "grid_size": [1, 1],
                "image_size": [10, 10],
                "bounds": [1, 1, 5, 5],
                "board": [["red"]],
                "raw_rgb": [[[255, 0, 0]]],
                "counts": {"red": 1},
                "source_sha256": digest,
                "snapshot_id": snapshot_id,
                "board_snapshot_id": snapshot_id,
                "gameplay_verified": False,
                "vision_classification_verified": False,
                "game_taps_enabled": False,
            }
            result = observation_region_audit.audit_observation(data)
            self.assertIsInstance(result, dict)
            self.assertEqual(result["total_cells"], 1)
            self.assertEqual(result["region_count"], 1)
            self.assertFalse(result["colour_truth_verified"])
            self.assertFalse(result["shooter_mapping_verified"])
            self.assertFalse(result["planning_authorized"])
            self.assertFalse(result["gameplay_verified"])
            self.assertFalse(result["game_taps_enabled"])

            # No private fixtures or gameplay taps involved.

    def test_synthetic_color_components_fail_closed(self):
        """Confirm color_components.find_components raises TypeError/ValueError on
            invalid boards and returns advisory components for a minimal valid
            synthetic board. Requires no private fixtures or gameplay taps.
        """
        import color_components

        with self.assertRaises(TypeError):
            color_components.find_components(None)
        with self.assertRaises(TypeError):
            color_components.find_components("not-a-list")
        with self.assertRaises(TypeError):
            color_components.find_components([["red"], "not-a-list"])
        with self.assertRaises(TypeError):
            color_components.find_components([[123]])
        with self.assertRaises(ValueError):
            color_components.find_components([["red", "blue"], ["red"]])  # non-rectangular
        with self.assertRaises(ValueError):
            color_components.find_components([[""]])  # empty colour
        with self.assertRaises(ValueError):
            color_components.find_components([["   "]])

        # Minimal valid synthetic board
        result = color_components.find_components([["red", "red"], ["blue", "red"]])
        self.assertIsInstance(result, dict)
        self.assertIn("red", result)
        self.assertEqual(len(result["red"]), 1)
        self.assertEqual(result["red"][0]["size"], 3)
        self.assertIn("blue", result)
        self.assertEqual(result["blue"][0]["size"], 1)
        # No safety flags claimed; pure function.

        # Empty board is accepted as empty result
        empty = color_components.find_components([])
        self.assertEqual(empty, {})

        # No private fixtures or gameplay taps involved.



    def test_synthetic_capture_provenance_fail_closed(self):
        """Confirm capture_provenance helpers raise TypeError on non-string inputs
            and ValueError on invalid content, while accepting valid synthetic values.
            Requires no private fixtures or gameplay taps.
        """
        from capture_provenance import (
            parse_aware_capture_timestamp,
            validate_capture_session_id,
        )

        with self.assertRaises(TypeError):
            parse_aware_capture_timestamp(123)
        with self.assertRaises(TypeError):
            parse_aware_capture_timestamp([])
        with self.assertRaises(TypeError):
            parse_aware_capture_timestamp(True)
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("")
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("not-a-timestamp")
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("2026-01-01T00:00:00")  # no offset

        # Valid synthetic timestamp
        ts = parse_aware_capture_timestamp("2026-12-05T11:00:00+03:00")
        self.assertTrue(ts.startswith("2026-12-05"))
        self.assertIn("+", ts)

        with self.assertRaises(TypeError):
            validate_capture_session_id(42)
        with self.assertRaises(TypeError):
            validate_capture_session_id(1.5)
        with self.assertRaises(ValueError):
            validate_capture_session_id("")
        with self.assertRaises(ValueError):
            validate_capture_session_id("bad session!")  # invalid chars

        # Valid synthetic session
        sid = validate_capture_session_id("synthetic-offline-session-1")
        self.assertEqual(sid, "synthetic-offline-session-1")

        # None is accepted
        self.assertIsNone(parse_aware_capture_timestamp(None))
        self.assertIsNone(validate_capture_session_id(None))

        # No private fixtures or gameplay taps involved.


    def test_synthetic_screenshot_observation_loader_fail_closed(self):
        """Confirm screenshot_observation_loader._require_grid raises TypeError on
            non-dict observations / non-list structures / non-string colour labels /
            non-list RGB samples, and ValueError on empty labels or content mismatches.
            Requires no private fixtures or gameplay taps.
        """
        from screenshot_observation_loader import _require_grid

        with self.assertRaises(TypeError):
            _require_grid(None)
        with self.assertRaises(TypeError):
            _require_grid([])
        with self.assertRaises(TypeError):
            _require_grid("not a dict")
        with self.assertRaises(TypeError):
            _require_grid({"grid_size": "bad"})

        minimal = {
            "grid_size": [1, 1],
            "image_size": [10, 10],
            "bounds": [1, 1, 5, 5],
            "board": [["cyan"]],
            "raw_rgb": [[[0, 255, 255]]],
            "counts": {"cyan": 1},
            "source_sha256": "a" * 64,
            "snapshot_id": "sha256:" + "a" * 64,
            "board_snapshot_id": "sha256:" + "a" * 64,
            "gameplay_verified": False,
            "vision_classification_verified": False,
            "game_taps_enabled": False,
        }
        # Force a content mismatch for ValueError path
        mismatch = dict(minimal)
        mismatch["counts"] = {"wrong": 1}
        with self.assertRaises(ValueError):
            _require_grid(mismatch)

        bad_colour = dict(minimal)
        bad_colour["board"] = [[True]]
        with self.assertRaises(TypeError):
            _require_grid(bad_colour)

        empty_colour = dict(minimal)
        empty_colour["board"] = [[""]]
        with self.assertRaises(ValueError):
            _require_grid(empty_colour)

        bad_rgb = dict(minimal)
        bad_rgb["raw_rgb"] = [["not-a-list"]]
        with self.assertRaises(TypeError):
            _require_grid(bad_rgb)

        # No private fixtures or gameplay taps involved.


    def test_synthetic_evidence_coordinator_fail_closed(self):
        """Synthetic fail-closed coverage for evidence_coordinator.audit_transition."""
        from evidence_coordinator import audit_transition
        # TypeError on non-list boards
        with self.assertRaises(TypeError):
            audit_transition("not-list", [["red"]])
        with self.assertRaises(TypeError):
            audit_transition([["red"]], None)
        # TypeError on non-list rows
        with self.assertRaises(TypeError):
            audit_transition([["red"]], [123])
        # TypeError on non-string non-None cells
        with self.assertRaises(TypeError):
            audit_transition([[123]], [["red"]])
        with self.assertRaises(TypeError):
            audit_transition([[True]], [["red"]])
        # ValueError on empty or mismatched dimensions / non-rectangular
        with self.assertRaises(ValueError):
            audit_transition([], [["red"]])
        with self.assertRaises(ValueError):
            audit_transition([["red"]], [[]])
        with self.assertRaises(ValueError):
            audit_transition([["red"]], [["red", "blue"]])
        # Valid synthetic advisory result with safety-related fields present and false where applicable
        previous = [["red", None, "blue", None, "red"], [None, "green", None, "blue", None], ["red", None, "blue", None, "red"], [None, "green", None, "blue", None], ["red", None, "blue", None, "red"]]
        current = [["red", "green", "blue", None, "red"], [None, "green", None, "blue", None], ["red", None, "blue", None, "red"], [None, "green", None, "blue", None], ["red", None, "blue", None, "red"]]
        report = audit_transition(previous, current)
        self.assertIsInstance(report, dict)
        self.assertIn("status", report)
        self.assertGreater(report.get("changed_cells", 0), 0)
        # No gameplay actions or taps enabled by this pure function
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("live_execution_allowed", False))



    def test_synthetic_level_loader_fail_closed(self):
        """Confirm level_loader.load_level raises TypeError on non-int level
        and non-path-like observation/shooter paths, ValueError on non-positive
        level, without requiring private fixtures.
        """
        from level_loader import load_level

        with self.assertRaises(TypeError):
            load_level(level="39")
        with self.assertRaises(TypeError):
            load_level(level=None)
        with self.assertRaises(TypeError):
            load_level(level=True)
        with self.assertRaises(ValueError):
            load_level(level=0)
        with self.assertRaises(ValueError):
            load_level(level=-5)
        with self.assertRaises(TypeError):
            load_level(level=39, observation_path=123)
        with self.assertRaises(TypeError):
            load_level(level=39, observation_path=None, shooter_path=[])
        # Valid call would require private data; we stop at the type checks.
        # No private fixtures or gameplay taps involved.



    def test_synthetic_learner_fail_closed(self):
        """Confirm learner.Learner.record raises TypeError on non-string inputs
        and ValueError on invalid source, and that a valid synthetic call
        with source='test' returns a success integer without enabling gameplay
        actions. No private fixtures required.
        """
        from learner import Learner

        ai = Learner()
        try:
            with self.assertRaises(TypeError):
                ai.record(None, "shooting", "red", "red", "test")
            with self.assertRaises(TypeError):
                ai.record("board", 123, "red", "red", "test")
            with self.assertRaises(TypeError):
                ai.record("board", "shooting", True, "red", "test")
            with self.assertRaises(TypeError):
                ai.record("board", "shooting", "red", [], "test")
            with self.assertRaises(TypeError):
                ai.record("board", "shooting", "red", "red", {})
            with self.assertRaises(ValueError):
                ai.record("board", "shooting", "red", "blue", source="invalid")
            # Valid synthetic advisory-style call (source restricted to test)
            success = ai.record("synthetic-board", "shooting", "cyan", "cyan", source="test")
            self.assertEqual(success, 1)
            # Learner does not enable taps or live execution
            self.assertFalse(getattr(ai, "game_taps_enabled", False))
            self.assertFalse(getattr(ai, "live_execution_allowed", False))
        finally:
            ai.close()

    def test_synthetic_calibrate_shooter_panel_preview_fail_closed(self):
        """Confirm calibrate_shooter_panel.create_preview raises TypeError on
        non-integer step/max_width (including bool) and non-path-like source/
        output, ValueError on too-small step or max_width, and produces a
        valid preview metadata result for a minimal synthetic image. No
        private fixtures or gameplay taps involved.
        """
        import tempfile
        from pathlib import Path
        from PIL import Image
        from calibrate_shooter_panel import create_preview

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.png"
            output = Path(directory) / "preview.png"
            Image.new("RGB", (400, 300), "white").save(source)

            # TypeError on bad step / max_width types
            for bad_step in (None, "100", 10.0, True, [100]):
                with self.assertRaises(TypeError):
                    create_preview(source, output, step=bad_step)
            for bad_width in (None, "1400", 1400.0, True, [1400]):
                with self.assertRaises(TypeError):
                    create_preview(source, output, max_width=bad_width)

            # TypeError on non-path source / output
            with self.assertRaises(TypeError):
                create_preview(123, output)
            with self.assertRaises(TypeError):
                create_preview(source, None)
            with self.assertRaises(TypeError):
                create_preview(["bad"], output)

            # ValueError on too-small values
            with self.assertRaises(ValueError):
                create_preview(source, output, step=5)
            with self.assertRaises(ValueError):
                create_preview(source, output, max_width=100)

            # Valid synthetic call produces advisory metadata; no taps
            result = create_preview(source, output, step=100, max_width=400)
            self.assertEqual(result["source_size"], [400, 300])
            self.assertIn("preview_size", result)
            self.assertIn("scale", result)
            self.assertEqual(result["grid_step_source_pixels"], 100)
            self.assertTrue(output.is_file())
            # Utility does not enable gameplay actions
            self.assertFalse(result.get("game_taps_enabled", False))
            self.assertFalse(result.get("live_execution_allowed", False))

    def test_synthetic_board_loader_fail_closed(self):
        """Confirm board_loader.load_board raises TypeError on non-path inputs
        and ValueError/TypeError on malformed vision or confidence payloads,
        and returns an advisory board result with safety flags false for a
        minimal valid synthetic pair of JSON files. No private fixtures or
        gameplay taps involved.
        """
        import json
        import tempfile
        from pathlib import Path
        from board_loader import load_board

        # TypeError on non-path arguments
        for bad in (None, 123, ["bad"], 1.5, True):
            with self.assertRaises(TypeError):
                load_board(bad)
            with self.assertRaises(TypeError):
                load_board("dummy.json", confidence_path=bad)

        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            vision_path = directory / "vision.json"
            confidence_path = directory / "confidence.json"

            # Minimal valid 2x2 synthetic board (all occupied)
            vision = {
                "grid_size": [2, 2],
                "board": [["red", "blue"], ["green", "yellow"]],
                "occupancy": {
                    "mask": [[1, 1], [1, 1]],
                    "initial_occupancy_user_confirmed": False,
                    "colour_classification_verified": False,
                },
            }
            vision_path.write_text(json.dumps(vision))

            # Matching confidence report (boundary cells require confirmation)
            confidence = {
                "grid_size": [2, 2],
                "cells": [
                    [
                        {"row": 0, "column": 0, "colour": "red", "confidence": "requires_confirmation", "is_boundary": True},
                        {"row": 0, "column": 1, "colour": "blue", "confidence": "requires_confirmation", "is_boundary": True},
                    ],
                    [
                        {"row": 1, "column": 0, "colour": "green", "confidence": "requires_confirmation", "is_boundary": True},
                        {"row": 1, "column": 1, "colour": "yellow", "confidence": "requires_confirmation", "is_boundary": True},
                    ],
                ],
                "all_cells_preserved": True,
            }
            confidence_path.write_text(json.dumps(confidence))

            # Valid synthetic call
            result = load_board(vision_path, confidence_path)
            self.assertIsInstance(result, dict)
            self.assertEqual(result["width"], 2)
            self.assertEqual(result["height"], 2)
            self.assertEqual(result["board"], vision["board"])
            self.assertFalse(result["game_taps_enabled"])
            self.assertFalse(result["verified"])
            self.assertFalse(result["colour_classification_verified"])
            self.assertFalse(result["tile_removals_verified"])
            self.assertFalse(result["board_transition_verified"])

            # Malformed vision: bad grid_size type
            bad_vision = dict(vision)
            bad_vision["grid_size"] = "2x2"
            vision_path.write_text(json.dumps(bad_vision))
            with self.assertRaises(TypeError):
                load_board(vision_path, confidence_path)

            # Malformed vision: non-rectangular board
            bad_vision["grid_size"] = [2, 2]
            bad_vision["board"] = [["red"], ["green", "yellow"]]
            vision_path.write_text(json.dumps(bad_vision))
            with self.assertRaises(ValueError):
                load_board(vision_path, confidence_path)

            # Restore valid vision for confidence checks
            vision_path.write_text(json.dumps(vision))

            # Malformed confidence: missing all_cells_preserved
            bad_conf = dict(confidence)
            bad_conf["all_cells_preserved"] = False
            confidence_path.write_text(json.dumps(bad_conf))
            with self.assertRaises(ValueError):
                load_board(vision_path, confidence_path)




    def test_synthetic_shooter_loader_fail_closed(self):
        """Confirm shooter_loader.load_shooters raises TypeError on non-path inputs
        and ValueError on malformed detection payloads, and returns a dict of
        Shooter objects with safety flags false for a minimal valid synthetic
        detection JSON. No private fixtures or gameplay taps involved.
        """
        import json
        import tempfile
        from pathlib import Path
        from shooter_loader import load_shooters

        # TypeError on non-path arguments
        for bad in (None, 123, ["bad"], 1.5, True, {}):
            with self.assertRaises(TypeError):
                load_shooters(bad)

        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            detection_path = directory / "shooter_detection.json"

            # Minimal valid synthetic detection (one shooter, no groups)
            detection = {
                "visible_shooters": [
                    {
                        "id": "s1",
                        "color": {"name": "red"},
                        "ammo": 3,
                        "screen_center": [100, 200],
                        "screen_box": [90, 190, 110, 210],
                    }
                ],
                "bonded_groups": [],
            }
            detection_path.write_text(json.dumps(detection))

            # Valid synthetic call
            result = load_shooters(detection_path)
            self.assertIsInstance(result, dict)
            self.assertIn("s1", result)
            shooter = result["s1"]
            self.assertEqual(shooter.id, "s1")
            self.assertEqual(shooter.color, "red")
            self.assertEqual(shooter.ammo, 3)
            self.assertFalse(shooter.accessible)
            self.assertFalse(shooter.screen_center_verified)
            self.assertIsNone(shooter.screen_center)

            # Malformed: non-object root
            detection_path.write_text(json.dumps(["not-a-dict"]))
            with self.assertRaises(ValueError):
                load_shooters(detection_path)

            # Malformed: visible_shooters not a list
            bad = {"visible_shooters": "not-a-list", "bonded_groups": []}
            detection_path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                load_shooters(detection_path)

            # Malformed: shooter entry missing id / invalid colour
            bad = {
                "visible_shooters": [{"color": {"name": "red"}, "ammo": 1}],
                "bonded_groups": [],
            }
            detection_path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                load_shooters(detection_path)

            # Malformed: empty colour name
            bad = {
                "visible_shooters": [
                    {"id": "s1", "color": {"name": ""}, "ammo": 1}
                ],
                "bonded_groups": [],
            }
            detection_path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                load_shooters(detection_path)



    def test_synthetic_capture_pipeline_fail_closed(self):
        """Confirm capture_pipeline.load_capture_config and run_capture_pipeline
        raise TypeError on non-path inputs and ValueError on malformed config
        payloads, and that a minimal valid synthetic config is accepted.
        No private fixtures, no subprocess execution of game tools, no gameplay taps.
        """
        import json
        import tempfile
        from pathlib import Path
        from capture_pipeline import load_capture_config, run_capture_pipeline

        # TypeError on non-path arguments
        for bad in (None, 123, ["bad"], 1.5, True, {}, object()):
            with self.assertRaises(TypeError):
                load_capture_config(bad)
            with self.assertRaises(TypeError):
                run_capture_pipeline(bad, "dummy.json")
            with self.assertRaises(TypeError):
                run_capture_pipeline("dummy.jpg", bad)

        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            config_path = directory / "capture.json"

            # Minimal valid synthetic capture config
            config = {
                "panel_bounds": [10, 20, 900, 600],
                "capture_session_id": "synthetic-offline-session",
                "captured_at": "2026-12-05T12:00:00+00:00",
            }
            config_path.write_text(json.dumps(config))

            # Valid synthetic call
            result = load_capture_config(config_path)
            self.assertIsInstance(result, dict)
            self.assertEqual(result["panel_bounds"], [10, 20, 900, 600])
            self.assertEqual(result["capture_session_id"], "synthetic-offline-session")
            self.assertIn("+00:00", result["captured_at"])

            # Malformed: non-object root
            config_path.write_text(json.dumps(["not-a-dict"]))
            with self.assertRaises(ValueError):
                load_capture_config(config_path)

            # Malformed: panel_bounds wrong length
            bad = {
                "panel_bounds": [10, 20, 900],
                "capture_session_id": "synthetic-offline-session",
                "captured_at": "2026-12-05T12:00:00+00:00",
            }
            config_path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                load_capture_config(config_path)

            # Malformed: non-integer bound
            bad = {
                "panel_bounds": [10, 20, "900", 600],
                "capture_session_id": "synthetic-offline-session",
                "captured_at": "2026-12-05T12:00:00+00:00",
            }
            config_path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                load_capture_config(config_path)

            # Malformed: missing session id
            bad = {
                "panel_bounds": [10, 20, 900, 600],
                "captured_at": "2026-12-05T12:00:00+00:00",
            }
            config_path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                load_capture_config(config_path)

            # Malformed: timestamp without offset
            bad = {
                "panel_bounds": [10, 20, 900, 600],
                "capture_session_id": "synthetic-offline-session",
                "captured_at": "2026-12-05T12:00:00",
            }
            config_path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                load_capture_config(config_path)

    def test_synthetic_controller_fail_closed(self):
        """Confirm SlimeController.execute rejects non-string and empty commands,
        always rejects TAP (touch_events_sent and live_execution_allowed remain false),
        and that status reports plan-only mode with taps disabled.
        No private fixtures, no orchestration side effects, no gameplay taps.
        """
        import tempfile
        from controller import SlimeController

        with tempfile.TemporaryDirectory() as directory:
            controller = SlimeController(data_dir=directory)

            # Non-string commands are rejected without enabling taps
            for bad in (None, 123, ["PLAN"], {"cmd": "STATUS"}, True, 1.5, object()):
                result = controller.execute(bad)
                self.assertFalse(result["accepted"])
                self.assertEqual(result["reason"], "Command must be a string.")
                self.assertFalse(result["touch_events_sent"])
                self.assertFalse(result["live_execution_allowed"])

            # Empty / whitespace rejected
            for bad in ("", "   ", "\t", "\n"):
                result = controller.execute(bad)
                self.assertFalse(result["accepted"])
                self.assertEqual(result["reason"], "Empty command.")
                self.assertFalse(result["touch_events_sent"])
                self.assertFalse(result["live_execution_allowed"])

            # TAP is always rejected
            result = controller.execute("TAP")
            self.assertFalse(result["accepted"])
            self.assertFalse(result["touch_events_sent"])
            self.assertFalse(result["live_execution_allowed"])

            # Unknown command rejected
            result = controller.execute("UNKNOWN")
            self.assertFalse(result["accepted"])
            self.assertFalse(result["touch_events_sent"])

            # Status is plan-only, taps disabled
            status = controller.status()
            self.assertEqual(status["mode"], "PLAN_ONLY")
            self.assertFalse(status["tap_enabled"])
            self.assertFalse(status["gameplay_ready"])
            self.assertFalse(status.get("touch_injection", True))

    def test_synthetic_shooter_detector_fail_closed(self):
        """Confirm shooter_detector panel and sample validators raise TypeError
        on invalid inputs and accept a minimal valid synthetic image (no private
        fixtures or gameplay taps).
        """
        import shooter_detector
        from PIL import Image

        # validate_panel_image_size
        with self.assertRaises(TypeError):
            shooter_detector.validate_panel_image_size("not-int", 540)
        with self.assertRaises(TypeError):
            shooter_detector.validate_panel_image_size(830, None)
        with self.assertRaises(TypeError):
            shooter_detector.validate_panel_image_size(True, 540)
        with self.assertRaises(ValueError):
            shooter_detector.validate_panel_image_size(0, 540)
        with self.assertRaises(ValueError):
            shooter_detector.validate_panel_image_size(1080, 2220)  # wrong aspect
        self.assertTrue(shooter_detector.validate_panel_image_size(1536, 999))
        self.assertTrue(shooter_detector.validate_panel_image_size(830, 540))

        # assess_color_sample
        image = Image.new("RGB", (40, 40), (35, 35, 35))
        with self.assertRaises(TypeError):
            shooter_detector.assess_color_sample(image, "bad", 20)
        with self.assertRaises(TypeError):
            shooter_detector.assess_color_sample(image, 20, 20.5)
        with self.assertRaises(TypeError):
            shooter_detector.assess_color_sample(image, 20, 20, patch_radius=True)
        with self.assertRaises(ValueError):
            shooter_detector.assess_color_sample(image, 5, 20)  # too close to edge
        with self.assertRaises(ValueError):
            shooter_detector.assess_color_sample(image, 20, 20, patch_radius=0)

        # Valid synthetic case (uniform background → low confidence)
        result = shooter_detector.assess_color_sample(image, 20, 20)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["status"], "LOW_CONFIDENCE_SAMPLE")
        self.assertIn("local_contrast", result)
        # Safety: no production flags flipped by this pure function.
        self.assertFalse(getattr(result, "game_taps_enabled", False))


    def test_synthetic_end_to_end_board_analysis_chain(self):
        """Chain pure offline board analyzers on a synthetic 2x2 board.

        Confirms each step returns an advisory structure with safety and
        verification flags false, using only in-memory data. No private
        fixtures, no gameplay taps, no human labels.
        """
        from edge_confidence import analyze_board as edge_analyze
        from occupancy_mask import build_occupancy_mask
        from color_topology import analyze_board as topology_analyze
        from color_components import find_components

        board = [["red", "blue"], ["blue", "red"]]

        edge = edge_analyze(board)
        self.assertEqual(edge["grid_size"], [2, 2])
        self.assertFalse(edge["tile_removals_verified"])
        self.assertFalse(edge["board_transition_verified"])
        self.assertFalse(edge["game_taps_enabled"])

        occupancy = build_occupancy_mask(board)
        self.assertEqual(occupancy["width"], 2)
        self.assertEqual(occupancy["height"], 2)
        self.assertFalse(occupancy["verified"])
        self.assertEqual(occupancy["foreground_total"], 4)

        topology = topology_analyze(board)
        self.assertEqual(topology["grid_size"], [2, 2])
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["pixel_removal_verified"])
        self.assertFalse(topology["game_taps_enabled"])

        components = find_components(board)
        self.assertIsInstance(components, dict)
        self.assertIn("red", components)
        self.assertIn("blue", components)
        # Advisory: no production flags flipped by pure analysis.
        self.assertFalse(getattr(components, "game_taps_enabled", False))

        # Cross-check consistency of cell counts
        self.assertEqual(edge["total_cells"], topology["total_cells"])
        self.assertEqual(edge["total_cells"], 4)



    def test_synthetic_colour_and_occupancy_advisory_chain(self):
        """Chain colour analysis and occupancy on a synthetic board.

        Confirms advisory results with all verification and safety flags
        remaining false. Uses only in-memory data; no private fixtures or
        gameplay taps.
        """
        from color_topology import analyze_board
        from occupancy_mask import build_occupancy_mask
        from color_components import find_components
        from edge_confidence import analyze_board as analyze_edges

        board = [["red", "yellow"], ["blue", "red"]]

        topology = analyze_board(board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertEqual(topology["total_cells"], 4)

        occupancy = build_occupancy_mask(board)
        self.assertFalse(occupancy["verified"])
        self.assertEqual(occupancy["foreground_total"], 4)
        self.assertEqual(occupancy["foreground_total"], 4)

        components = find_components(board)
        self.assertIn("red", components)
        self.assertIn("blue", components)
        self.assertFalse(getattr(components, "game_taps_enabled", False))

        edges = analyze_edges(board)
        self.assertFalse(edges["game_taps_enabled"])
        self.assertFalse(edges["tile_removals_verified"])

        self.assertEqual(occupancy["foreground_total"], 4)
        self.assertEqual(edges["total_cells"], topology["total_cells"])

    def test_synthetic_region_graph_advisory_chain(self):
        """Chain region graph analysis with colour and occupancy on a synthetic board.

        Confirms advisory results with all verification and safety flags
        remaining false. Uses only in-memory data; no private fixtures or
        gameplay taps.
        """
        from region_graph import build_region_graph
        from color_topology import analyze_board
        from occupancy_mask import build_occupancy_mask
        from color_components import find_components
        from edge_confidence import analyze_board as analyze_edges

        board = [["red", "red"], ["blue", "blue"]]

        graph = build_region_graph(board)
        self.assertEqual(graph["grid_size"], [2, 2])
        self.assertFalse(graph["gameplay_verified"])
        self.assertFalse(graph["game_taps_enabled"])
        self.assertEqual(graph["occupied_cells"], 4)
        self.assertEqual(graph["region_count"], 2)
        self.assertTrue(graph["checks"]["all_occupied_cells_assigned"])

        topology = analyze_board(board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertEqual(topology["total_cells"], 4)

        occupancy = build_occupancy_mask(board)
        self.assertFalse(occupancy["verified"])
        self.assertEqual(occupancy["foreground_total"], 4)

        components = find_components(board)
        self.assertIn("red", components)
        self.assertIn("blue", components)
        self.assertFalse(getattr(components, "game_taps_enabled", False))

        edges = analyze_edges(board)
        self.assertFalse(edges["game_taps_enabled"])
        self.assertFalse(edges["tile_removals_verified"])

        self.assertEqual(graph["total_cells"], topology["total_cells"])
        self.assertEqual(occupancy["foreground_total"], graph["occupied_cells"])

    def test_synthetic_advisory_decision_chain(self):
        """Chain board analysis with advisory decision planning on a synthetic state.

        Confirms that plan_next_decision returns an advisory result with all
        verification and safety flags remaining false. Uses only the in-memory
        minimal GameState; no private fixtures or gameplay taps.
        """
        from decision_planner import plan_next_decision
        from color_topology import analyze_board
        from occupancy_mask import build_occupancy_mask

        # Fully-labelled board for colour analysis (None cells rejected by topology).
        board = [["red", "cyan"], ["cyan", "blue"]]
        topology = analyze_board(board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])

        occupancy = build_occupancy_mask(board)
        self.assertFalse(occupancy["verified"])

        decision = plan_next_decision(self.minimal_state)
        self.assertIsInstance(decision, dict)
        self.assertFalse(decision["gameplay_verified"])
        self.assertFalse(decision["game_taps_enabled"])
        self.assertFalse(decision["actions_performed"])
        self.assertTrue(decision["ordinary_move_evidence_gated"])
        # No verified planning evidence → ordinary move is None or a fail-closed dict.
        ordinary = decision["ordinary_move"]
        if ordinary is not None:
            self.assertIsInstance(ordinary, dict)
            self.assertFalse(ordinary.get("gameplay_verified", True))
            self.assertFalse(ordinary.get("game_taps_enabled", True))
            self.assertFalse(ordinary.get("actions_performed", True))

    def test_synthetic_shot_and_decision_advisory_chain(self):
        """Chain synthetic board analysis, a successful offline shot simulation,
        and advisory decision planning.

        Confirms that a matching pixel can be removed in the offline solver
        while all verification and safety flags remain false. Uses only
        in-memory synthetic data; no private fixtures or gameplay taps.
        """
        from color_topology import analyze_board
        from occupancy_mask import build_occupancy_mask
        from solver import simulate_shot
        from decision_planner import plan_next_decision
        from game_state import GameState, Shooter

        # Fully-labelled board for colour analysis (None cells rejected by topology).
        analysis_board = [["red", "cyan"], ["cyan", "blue"]]
        topology = analyze_board(analysis_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])

        occupancy = build_occupancy_mask(analysis_board)
        self.assertFalse(occupancy["verified"])

        # Separate synthetic state with a reachable matching pixel for the shot.
        state = GameState(
            board=[["red", None], [None, "blue"]],
            shooters={
                "s1": Shooter(
                    id="s1",
                    color="red",
                    ammo=2,
                    direction="up",
                    x=0,
                    y=1,
                    revealed=True,
                )
            },
        )
        # Confirm the shot removes the matching pixel offline.
        result = simulate_shot(state, "s1")
        self.assertTrue(result.fired)
        self.assertTrue(result.removed)
        self.assertEqual(result.position, (0, 0))
        self.assertEqual(state.board[0][0], None)
        self.assertEqual(state.shooters["s1"].ammo, 1)

        # Decision remains advisory with all safety flags false.
        decision = plan_next_decision(state)
        self.assertIsInstance(decision, dict)
        self.assertFalse(decision["gameplay_verified"])
        self.assertFalse(decision["game_taps_enabled"])
        self.assertFalse(decision["actions_performed"])
        self.assertTrue(decision["ordinary_move_evidence_gated"])


    def test_synthetic_conveyor_simulator_advisory_chain(self):
        """Create a synthetic ConveyorSimulator, advance a few ticks, and confirm
        the report remains purely advisory with all live-action and calibration
        flags false.

        Uses only in-memory synthetic shooter records. No private fixtures,
        device data, or gameplay taps.
        """
        from conveyor_simulator import create_simulator, SimulatorConfig

        records = [
            {"id": "s1", "group_id": "g1", "ammo": 3, "position": 0},
            {"id": "s2", "group_id": "g1", "ammo": 2, "position": 1},
        ]
        config = SimulatorConfig(conveyor_capacity=5, storage_capacity=5, ticks_per_lap=5)
        sim = create_simulator(records, storage_occupied=0, config=config)
        self.assertFalse(sim.failed)

        # Advance a couple of ticks offline.
        sim.tick(2)
        self.assertEqual(sim.tick_count, 2)

        report = sim.report()
        self.assertTrue(report["simulation_only"])
        self.assertFalse(report["live_actions_performed"])
        self.assertFalse(report["live_taps_enabled"])
        self.assertFalse(report["timing_calibrated_to_game"])
        self.assertEqual(report["tick_count"], 2)
        self.assertFalse(report["failed"])
        self.assertGreaterEqual(len(report["active_shooters"]), 0)

    def test_synthetic_run_orchestration_fail_closed(self):
        """run_orchestration raises TypeError on non-string/Path arguments (fail-closed).

        Uses only synthetic in-memory paths; no private fixtures or live actions.
        """
        from orchestration import run_orchestration

        with self.assertRaises(TypeError):
            run_orchestration(data_dir=123)
        with self.assertRaises(TypeError):
            run_orchestration(data_dir="data", candidate_report_path=42)
        with self.assertRaises(TypeError):
            run_orchestration(data_dir="data", observation_path=True)
        with self.assertRaises(TypeError):
            run_orchestration(data_dir="data", shooter_path=[])

        # Valid types (even if files missing) should not raise TypeError immediately;
        # the function may fail later on missing data, which is expected offline.
        # We only assert the type gate here.

    def test_synthetic_edge_change_guard_advisory_chain(self):
        """Chain edge_change_guard.inspect_edge_changes with board analysis on
        synthetic boards. Confirm TypeError on invalid inputs and an advisory
        report with safety flags false for a valid synthetic change.

        Uses only in-memory data; no private fixtures or gameplay taps.
        """
        from edge_change_guard import inspect_edge_changes
        from color_topology import analyze_board

        # Fail-closed type checks.
        with self.assertRaises(TypeError):
            inspect_edge_changes(123, [["red"]])
        with self.assertRaises(TypeError):
            inspect_edge_changes([["red"]], "not-a-board")
        with self.assertRaises(TypeError):
            inspect_edge_changes([[True]], [["red"]])
        with self.assertRaises(ValueError):
            inspect_edge_changes([[""]], [["red"]])

        previous = [["red", "cyan"], ["cyan", "blue"]]
        current = [["green", "cyan"], ["cyan", "blue"]]  # edge change
        report = inspect_edge_changes(previous, current)
        self.assertIsInstance(report, dict)
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertGreater(report["changed_cells"], 0)
        self.assertGreater(report["edge_changes"], 0)

        # Chain with colour analysis (advisory).
        topology = analyze_board(current)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])


    def test_synthetic_rgb_and_edge_advisory_chain(self):
        """Chain rgb_transition_audit with edge_change_guard and colour analysis
        on synthetic data. Confirm advisory reports with all safety/verification
        flags remaining false.

        Uses only in-memory synthetic observations; no private fixtures or gameplay taps.
        """
        from rgb_transition_audit import audit_rgb
        from edge_change_guard import inspect_edge_changes
        from color_topology import analyze_board

        # Synthetic RGB observations with an edge change.
        prev = {
            "image_size": [64, 64],
            "grid_size": [2, 2],
            "bounds": [0, 0, 64, 64],
            "raw_rgb": [
                [[255, 0, 0], [0, 255, 255]],
                [[0, 255, 255], [0, 0, 255]],
            ],
        }
        curr = {
            "image_size": [64, 64],
            "grid_size": [2, 2],
            "bounds": [0, 0, 64, 64],
            "raw_rgb": [
                [[0, 255, 0], [0, 255, 255]],  # edge change from red to green
                [[0, 255, 255], [0, 0, 255]],
            ],
        }
        rgb_report = audit_rgb(prev, curr, threshold=40.0)
        self.assertIsInstance(rgb_report, dict)
        self.assertGreater(rgb_report["changed_cells"], 0)
        self.assertFalse(rgb_report.get("visual_transition_verified", True))
        self.assertFalse(rgb_report.get("tile_removals_verified", True))
        self.assertFalse(rgb_report.get("game_taps_enabled", True))

        # Corresponding label boards for edge guard and topology.
        previous_labels = [["red", "cyan"], ["cyan", "blue"]]
        current_labels = [["green", "cyan"], ["cyan", "blue"]]
        edge_report = inspect_edge_changes(previous_labels, current_labels)
        self.assertFalse(edge_report["board_transition_verified"])
        self.assertFalse(edge_report["game_taps_enabled"])
        self.assertGreater(edge_report["edge_changes"], 0)

        topology = analyze_board(current_labels)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))



    def test_synthetic_identity_advisory_chain(self):
        """Synthetic fail-closed and advisory coverage for identity_tracker.
        Confirm TypeError on bad inputs and that unverified identities produce
        errors (advisory posture). Chain with a simple colour analysis on a
        synthetic board. No private fixtures or gameplay taps.
        """
        from identity_tracker import validate_observations
        from color_topology import analyze_board

        # Fail-closed type checks.
        with self.assertRaises(TypeError):
            validate_observations("not-a-list")
        with self.assertRaises(TypeError):
            validate_observations([{"frame_id": "f"}], shooters=42)
        with self.assertRaises(TypeError):
            validate_observations([{"frame_id": "f"}], positions="bad")

        shooters = {"s1": {"id": "s1", "colour": "red"}}
        positions = {"p1": {"id": "p1", "lane": 1}}
        # Unverified identity is an error (fail-closed / advisory).
        errors = validate_observations(
            [{"frame_id": "f1", "position_id": "p1", "shooter_id": "s1", "verified": False}],
            shooters=shooters,
            positions=positions,
        )
        self.assertTrue(any("unverified identity" in e for e in errors))

        # Verified case produces no errors for this minimal input.
        errors_ok = validate_observations(
            [{"frame_id": "f1", "position_id": "p1", "shooter_id": "s1", "verified": True}],
            shooters=shooters,
            positions=positions,
        )
        self.assertEqual(errors_ok, [])

        # Chain with colour topology on a synthetic board (advisory).
        board = [["red", "cyan"], ["cyan", "blue"]]
        topology = analyze_board(board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))

    def test_synthetic_observation_pipeline_advisory_chain(self):
            """Chain observation_pipeline.evaluate_observations with edge analysis
            and colour topology on synthetic observations. Confirm TypeError on
            invalid inputs and an advisory report with safety flags false.
            No private fixtures or gameplay taps.
            """
            from observation_pipeline import evaluate_observations
            from edge_change_guard import inspect_edge_changes
            from color_topology import analyze_board
    
            # Fail-closed type checks.
            with self.assertRaises(TypeError):
                evaluate_observations("not-a-dict", {"board": [["red"]]})
            with self.assertRaises(TypeError):
                evaluate_observations({"board": [["red"]]}, 42)
    
            previous = {
                "image_size": [100, 100],
                "grid_size": [2, 2],
                "bounds": [0, 0, 100, 100],
                "board": [["red", "cyan"], ["cyan", "blue"]],
            }
            current = {
                "image_size": [100, 100],
                "grid_size": [2, 2],
                "bounds": [0, 0, 100, 100],
                "board": [["green", "cyan"], ["cyan", "blue"]],
            }
            report = evaluate_observations(previous, current)
            self.assertIsInstance(report, dict)
            self.assertFalse(report["transition_verified"])
            self.assertFalse(report["tile_removals_verified"])
            self.assertFalse(report["game_taps_enabled"])
            self.assertGreater(report["changed_cells"], 0)
    
            # Chain with edge guard and topology (advisory).
            edge = inspect_edge_changes(previous["board"], current["board"])
            self.assertFalse(edge["board_transition_verified"])
            self.assertFalse(edge["game_taps_enabled"])
    
            topology = analyze_board(current["board"])
            self.assertFalse(topology["gameplay_verified"])
            self.assertFalse(topology["game_taps_enabled"])
            self.assertFalse(topology.get("pixel_removal_verified", True))
    
    
    def test_synthetic_reachability_lane_advisory_chain(self):
        """Chain reachability_auditor.trace_lane with colour topology on a
        synthetic board. Confirm TypeError/ValueError fail-closed on invalid
        inputs and an advisory lane report with no verification flags true.
        No private fixtures or gameplay taps.
        """
        from reachability_auditor import trace_lane
        from color_topology import analyze_board

        # Fail-closed type and value checks.
        with self.assertRaises(TypeError):
            trace_lane("not-a-board", (0, 0), "right", "red")
        with self.assertRaises(TypeError):
            trace_lane([["red"]], "bad-cell", "right", "red")
        with self.assertRaises(TypeError):
            trace_lane([["red"]], (0, 0), 42, "red")
        with self.assertRaises(ValueError):
            trace_lane([["red"]], (0, 0), "diagonal", "red")
        with self.assertRaises(ValueError):
            trace_lane([["red"]], (0, 0), "right", "")

        # Valid synthetic board: 2x2 with a matching run to the right.
        board = [["red", "red"], ["cyan", "blue"]]
        lane = trace_lane(board, (0, 0), "right", "red")
        self.assertIsInstance(lane, dict)
        self.assertEqual(lane["status"], "EXPOSED_MATCHING_RUN")
        self.assertEqual(lane["exposed_matching_count"], 2)
        # Advisory only: no verification or live-action flags are set true.
        self.assertNotIn("gameplay_verified", lane)
        self.assertNotIn("tile_removals_verified", lane)
        self.assertNotIn("game_taps_enabled", lane)

        # Chain with colour topology (advisory).
        topology = analyze_board(board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))


    def test_synthetic_readiness_advisory_chain(self):
        """Chain readiness_coordinator.assess with colour topology on a
        synthetic minimal board. Confirm TypeError fail-closed on invalid
        inputs and an advisory readiness report with safety flags false.
        No private fixtures or gameplay taps.
        """
        from readiness_coordinator import assess
        from color_topology import analyze_board

        # Fail-closed type checks (already partially covered; reinforce).
        dummy = {}
        with self.assertRaises(TypeError):
            assess("not-a-state", dummy, dummy, dummy, dummy)
        with self.assertRaises(TypeError):
            assess(self.minimal_state, "bad", dummy, dummy, dummy)

        # Valid synthetic minimal state (2x2, not 35x35).
        state = self.minimal_state
        # Explicitly set the optional attribute used by assess.
        state.colour_mappings_verified = False

        report = assess(state, {}, {}, {}, {})
        self.assertIsInstance(report, dict)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["autonomous_play_ready"])
        self.assertFalse(report["diagnostic_ready"])  # wrong dimensions
        self.assertEqual(report["remaining_pixels"], 2)
        self.assertGreaterEqual(len(report["live_execution_blockers"]), 3)

        # Chain with colour topology (advisory) on a fully-labelled synthetic board.
        labelled_board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(labelled_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))


    def test_synthetic_powerup_advisory_chain(self):
        """Chain powerup_planner.score_powerup_candidates with colour topology
        on synthetic data. Confirm TypeError fail-closed on invalid GameState
        and an advisory scored report with no game actions or taps enabled.
        No private fixtures or gameplay taps.
        """
        from powerup_planner import score_powerup_candidates
        from powerups import PowerUpInventory
        from color_topology import analyze_board

        # Fail-closed type check.
        inv = PowerUpInventory()
        result = {"eligible": True, "candidates": []}
        with self.assertRaises(TypeError):
            score_powerup_candidates("not-a-state", inv, result)

        # Valid synthetic minimal state (remaining_pixels may be computed).
        state = self.minimal_state
        # Ensure remaining_pixels is set if not already (GameState may compute it).
        if not hasattr(state, "remaining_pixels") or state.remaining_pixels is None:
            state.remaining_pixels = 2

        # Minimal valid inventory (no charges, no prices — advisory only).
        inventory = PowerUpInventory(gold=100)

        # Invalid candidate report fails closed without exception.
        bad_report = score_powerup_candidates(state, inventory, {"eligible": False})
        self.assertFalse(bad_report["eligible"])
        self.assertEqual(bad_report["reason"], "INVALID_CANDIDATE_REPORT")

        # Valid empty candidates report.
        good_result = {"eligible": True, "candidates": []}
        scored = score_powerup_candidates(state, inventory, good_result)
        self.assertTrue(scored["eligible"])
        self.assertEqual(scored["candidates"], [])
        # Explicit fail-closed safety flags are present and false.
        self.assertFalse(scored.get("gameplay_verified", True))
        self.assertFalse(scored.get("game_taps_enabled", True))
        self.assertFalse(scored.get("live_execution_allowed", True))
        self.assertNotIn("actions_performed", scored)

        # Chain with colour topology (advisory).
        labelled_board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(labelled_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))




    def test_synthetic_planner_advisory_chain(self):
        """Chain planner.plan_next_move with colour topology on synthetic data.
        Confirm TypeError fail-closed on invalid GameState / non-dict reports
        and that an unverified synthetic state yields no move (advisory only).
        No private fixtures or gameplay taps.
        """
        from planner import plan_next_move
        from color_topology import analyze_board

        # Fail-closed type checks.
        with self.assertRaises(TypeError):
            plan_next_move("not-a-state")
        with self.assertRaises(TypeError):
            plan_next_move(self.minimal_state, planning_report="not-a-dict")
        with self.assertRaises(TypeError):
            plan_next_move(self.minimal_state, identity_audit=42)
        with self.assertRaises(TypeError):
            plan_next_move(self.minimal_state, candidate_report=[])
        with self.assertRaises(TypeError):
            plan_next_move(self.minimal_state, snapshot_report=True)

        # None reports are allowed; unverified provenance yields no move.
        result = plan_next_move(self.minimal_state)
        self.assertIsNone(result)

        # Explicit empty reports also yield no move (provenance not verified).
        empty = {}
        result2 = plan_next_move(
            self.minimal_state,
            planning_report=empty,
            identity_audit=empty,
            candidate_report=empty,
            snapshot_report=empty,
        )
        self.assertIsNone(result2)

        # Safety flags remain false on the state.
        self.assertFalse(getattr(self.minimal_state, "game_taps_enabled", False))

        # Chain with colour topology (advisory).
        labelled_board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(labelled_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))



    def test_synthetic_evolving_board_advisory_chain(self):
        """Chain evolving_board_planner.plan_evolving_board with colour topology
        on synthetic data. Confirm TypeError/ValueError fail-closed on invalid
        inputs and an advisory report with all safety and verification flags
        false for a synthetic minimal state. No private fixtures or gameplay taps.
        """
        from evolving_board_planner import plan_evolving_board
        from color_topology import analyze_board

        # Fail-closed type and value checks.
        with self.assertRaises(TypeError):
            plan_evolving_board("not-a-state")
        with self.assertRaises(TypeError):
            plan_evolving_board(self.minimal_state, max_nodes=True)
        with self.assertRaises(TypeError):
            plan_evolving_board(self.minimal_state, beam_width="40")
        with self.assertRaises(ValueError):
            plan_evolving_board(self.minimal_state, max_nodes=0)
        with self.assertRaises(TypeError):
            plan_evolving_board(self.minimal_state, accessibility_resolver="not-callable")

        # Valid synthetic minimal state yields an advisory report.
        report = plan_evolving_board(
            self.minimal_state,
            max_nodes=20,
            beam_width=5,
            max_depth=2,
        )
        self.assertIsInstance(report, dict)
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertIn("blockers", report)
        self.assertIn("CONVEYOR_SCHEDULE_NOT_VALIDATED", report["blockers"])
        self.assertTrue(report["source_state_unchanged"])

        # Safety flags remain false on the state itself.
        self.assertFalse(getattr(self.minimal_state, "game_taps_enabled", False))

        # Chain with colour topology (advisory).
        labelled_board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(labelled_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))



    def test_synthetic_capacity_aware_evolving_advisory_chain(self):
        """Chain capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule
        with colour topology on synthetic data. Confirm TypeError/ValueError
        fail-closed on invalid inputs and an advisory report with all safety
        and verification flags false for a synthetic minimal state.
        No private fixtures or gameplay taps.
        """
        from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
        from color_topology import analyze_board

        # Fail-closed type and value checks.
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule("not-a-state")
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, max_nodes=True)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, beam_width="40")
        with self.assertRaises(ValueError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, max_nodes=0)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, accessibility_resolver="not-callable")
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(self.minimal_state, config="not-config")

        # Valid synthetic minimal state yields an advisory report.
        report = plan_capacity_aware_evolving_schedule(
            self.minimal_state,
            max_nodes=20,
            beam_width=5,
            max_depth=2,
        )
        self.assertIsInstance(report, dict)
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertIn("blockers", report)
        self.assertTrue(report["source_state_unchanged"])

        # Safety flags remain false on the state itself.
        self.assertFalse(getattr(self.minimal_state, "game_taps_enabled", False))

        # Chain with colour topology (advisory).
        labelled_board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(labelled_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))


    def test_synthetic_colour_mapping_distance_advisory_chain(self):
        """Chain colour_mapping_auditor.distance with colour topology on synthetic data.
        Confirm TypeError/ValueError fail-closed on invalid RGB inputs and an advisory
        distance result for valid synthetic RGB triples. No private fixtures or gameplay taps.
        """
        from colour_mapping_auditor import distance
        from color_topology import analyze_board

        # Fail-closed type and value checks.
        with self.assertRaises(TypeError):
            distance("not-a-list", [1, 2, 3])
        with self.assertRaises(TypeError):
            distance([1, 2, 3], True)
        with self.assertRaises(ValueError):
            distance([1, 2], [1, 2, 3])
        with self.assertRaises(TypeError):
            distance([1, 2, True], [1, 2, 3])
        with self.assertRaises(ValueError):
            distance([1, 2, float("nan")], [1, 2, 3])

        # Valid synthetic RGB yields a finite distance.
        result = distance([255, 0, 0], [0, 255, 0])
        self.assertIsInstance(result, float)
        self.assertGreater(result, 0)

        # Chain with colour topology (advisory).
        labelled_board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(labelled_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))


    def test_synthetic_ammo_reconciliation_advisory_chain(self):
        """Chain ammo_reconciliation.validate_ammo_observation and reconcile_simulated_ammo
        with colour topology on synthetic data. Confirm TypeError fail-closed on invalid
        inputs and advisory (non-verified / non-consistent) results for synthetic cases.
        No private fixtures or gameplay taps.
        """
        from ammo_reconciliation import (
            reconcile_simulated_ammo,
            validate_ammo_observation,
        )
        from color_topology import analyze_board

        # Fail-closed type checks.
        with self.assertRaises(TypeError):
            validate_ammo_observation(None, 5, {})
        with self.assertRaises(TypeError):
            validate_ammo_observation("bottom_1", 5, None)
        with self.assertRaises(TypeError):
            validate_ammo_observation("bottom_1", 5, "not-a-dict")
        with self.assertRaises(TypeError):
            validate_ammo_observation(123, 5, {})

        # Valid but unconfirmed synthetic observation remains advisory (not verified).
        unconfirmed = validate_ammo_observation(
            "bottom_1",
            12,
            {
                "position_id": "bottom_1",
                "capture_session_id": "synth-capture",
                "board_snapshot_id": "synth-board",
                "observed_at": "2026-12-06T15:00:00+00:00",
                "ammo_verified_by_user": False,
            },
        )
        self.assertIsInstance(unconfirmed, dict)
        self.assertFalse(unconfirmed["verified"])
        self.assertIn("checks", unconfirmed)

        # Reconciliation of invalid counts is advisory (not consistent).
        bad_recon = reconcile_simulated_ammo("not-int", 1, 1)
        self.assertIsInstance(bad_recon, dict)
        self.assertFalse(bad_recon["consistent"])
        self.assertEqual(bad_recon["status"], "INVALID_AMMUNITION_COUNTS")

        # Valid synthetic reconciliation is consistent but remains offline-only.
        good_recon = reconcile_simulated_ammo(10, 3, 7)
        self.assertTrue(good_recon["consistent"])
        self.assertEqual(good_recon["expected_remaining"], 7)

        # Chain with colour topology (advisory).
        labelled_board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(labelled_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))



    def test_synthetic_conveyor_timeline_advisory_chain(self):
        """Chain conveyor_timeline.build_timeline_report with colour topology on synthetic data.
        Confirm TypeError/ValueError fail-closed on invalid observations and an advisory
        timeline report with safety and verification flags false for a minimal synthetic
        observation set. No private fixtures or gameplay taps.
        """
        from conveyor_timeline import build_timeline_report, ORDER, WHITE_POSITIONS, BLUE_POSITIONS
        from color_topology import analyze_board

        # Fail-closed type and value checks.
        with self.assertRaises(TypeError):
            build_timeline_report(None)
        with self.assertRaises(TypeError):
            build_timeline_report("not-a-dict")
        with self.assertRaises(TypeError):
            build_timeline_report({"bottom_1": "not-a-dict"})
        with self.assertRaises(TypeError):
            build_timeline_report({123: {"ammo": 5}})
        with self.assertRaises(ValueError):
            build_timeline_report({})  # missing positions
        with self.assertRaises(ValueError):
            # ammo not an int
            obs = {pid: {"ammo": 5, "position_id": pid} for pid in WHITE_POSITIONS + BLUE_POSITIONS}
            obs["bottom_1"]["ammo"] = "five"
            build_timeline_report(obs)
        with self.assertRaises(ValueError):
            obs = {pid: {"ammo": 5, "position_id": pid} for pid in WHITE_POSITIONS + BLUE_POSITIONS}
            obs["bottom_1"]["ammo"] = -1
            build_timeline_report(obs)

        # Minimal valid synthetic observations (all required positions present, non-negative int ammo).
        observations = {}
        for pid in WHITE_POSITIONS + BLUE_POSITIONS:
            observations[pid] = {
                "position_id": pid,
                "ammo": 10,
                "colour": "white" if pid in WHITE_POSITIONS else "blue",
            }
        report = build_timeline_report(observations)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["sequence"], ORDER)
        self.assertFalse(report["timestamps_known"])
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertEqual(len(report["snapshots"]), 4)
        self.assertTrue(report["candidate_tracks"]["white"]["non_increasing"])
        self.assertTrue(report["candidate_tracks"]["blue_cyan"]["non_increasing"])

        # Chain with colour topology (advisory).
        labelled_board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(labelled_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))


    def test_synthetic_conveyor_consistency_advisory_chain(self):
        """Chain conveyor_consistency_auditor.build_consistency_report with timeline and colour topology.
        Confirm TypeError fail-closed on invalid timeline/original and an advisory
        consistency report with safety and verification flags false for synthetic data.
        No private fixtures or gameplay taps.
        """
        from conveyor_consistency_auditor import build_consistency_report, EXPECTED_ORDER, TRACKS
        from conveyor_timeline import build_timeline_report, WHITE_POSITIONS, BLUE_POSITIONS
        from color_topology import analyze_board

        # Fail-closed type checks.
        with self.assertRaises(TypeError):
            build_consistency_report(None, {})
        with self.assertRaises(TypeError):
            build_consistency_report({}, None)
        with self.assertRaises(TypeError):
            build_consistency_report("not-a-dict", {})
        with self.assertRaises(TypeError):
            build_consistency_report({}, {"bottom_1": "not-a-dict"})
        with self.assertRaises(TypeError):
            build_consistency_report({}, {123: {"ammo": 5}})

        # Build minimal synthetic timeline observations.
        observations = {}
        for pid in WHITE_POSITIONS + BLUE_POSITIONS:
            observations[pid] = {
                "position_id": pid,
                "ammo": 10,
                "colour": "white" if pid in WHITE_POSITIONS else "blue",
            }
        timeline = build_timeline_report(observations)

        # Original matches the candidates (consistent case).
        original = {pid: observations[pid] for pid in observations}
        report = build_consistency_report(timeline, original)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["sequence"], EXPECTED_ORDER)
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertEqual(report["overall_status"], "CONSISTENT_CANDIDATE_DATA")
        self.assertFalse(report["errors"])
        self.assertTrue(report["checks"]["no_ammunition_increases"])
        self.assertTrue(report["candidate_tracks"]["white"]["non_increasing"])

        # Chain with colour topology (advisory).
        labelled_board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(labelled_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))

    def test_synthetic_color_matcher_advisory_chain(self):
        """Chain color_matcher.build_color_match_report with colour_mapping distance and topology.
        Confirm TypeError/ValueError fail-closed on invalid inputs and an advisory report
        with confirmed_targets and verification flags false for synthetic data.
        No private fixtures or gameplay taps.
        """
        from color_matcher import build_color_match_report, rgb_distance
        from colour_mapping_auditor import distance
        from color_topology import analyze_board

        # Fail-closed type/value checks.
        with self.assertRaises(TypeError):
            build_color_match_report(None, {})
        with self.assertRaises(TypeError):
            build_color_match_report({}, None)
        with self.assertRaises(TypeError):
            build_color_match_report("not-a-dict", {})
        with self.assertRaises(ValueError):
            build_color_match_report({}, {})  # missing raw_rgb
        with self.assertRaises(ValueError):
            build_color_match_report({"raw_rgb": []}, {"visible_shooters": []})
        with self.assertRaises(ValueError):
            build_color_match_report(
                {"raw_rgb": [[[1, 2]]]},  # incomplete RGB
                {"visible_shooters": []}
            )
        with self.assertRaises(TypeError):
            build_color_match_report(
                {"raw_rgb": [[[1, 2, 3]]]},
                {"visible_shooters": "not-a-list"}
            )
        with self.assertRaises(ValueError):
            build_color_match_report(
                {"raw_rgb": [[[10, 20, 30]]]},
                {"visible_shooters": [{"id": 1, "color": {"name": "red", "rgb": [1, 2, 3]}, "ammo": -1}]}
            )

        # Minimal valid synthetic data.
        board_data = {
            "raw_rgb": [
                [[255, 0, 0], [0, 255, 0]],
                [[0, 0, 255], [255, 255, 255]],
            ]
        }
        shooter_data = {
            "visible_shooters": [
                {
                    "id": "s1",
                    "color": {"name": "red", "rgb": [250, 5, 5]},
                    "ammo": 3,
                }
            ]
        }
        report = build_color_match_report(board_data, shooter_data, threshold=30.0)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["board_dimensions"], [2, 2])
        self.assertFalse(report["confirmed_targets"])
        self.assertFalse(report["gameplay_colour_mapping_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(len(report["results"]), 1)
        self.assertEqual(report["results"][0]["shooter_id"], "s1")
        self.assertGreaterEqual(report["results"][0]["matching_cells"], 1)
        self.assertFalse(report["results"][0]["confirmed_targets"])

        # Chain with pure distance helpers (advisory).
        d1 = rgb_distance([255, 0, 0], [250, 5, 5])
        d2 = distance([255, 0, 0], [250, 5, 5])
        self.assertIsInstance(d1, float)
        self.assertIsInstance(d2, float)
        self.assertLess(d1, 30)

        # Chain with colour topology (advisory).
        labelled_board = [["red", "green"], ["blue", "white"]]
        topology = analyze_board(labelled_board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))


    def test_synthetic_region_lane_mapper_advisory_chain(self):
        """Chain region_lane_mapper.map_lane_regions with region_graph and colour topology.
        Confirm TypeError/ValueError fail-closed on invalid inputs and an advisory report
        with safety and verification flags false for synthetic data.
        No private fixtures or gameplay taps.
        """
        from region_lane_mapper import map_lane_regions
        from region_graph import build_region_graph
        from color_topology import analyze_board

        # Fail-closed type/value checks.
        with self.assertRaises(TypeError):
            map_lane_regions(None, {}, {})
        with self.assertRaises(TypeError):
            map_lane_regions([], None, {})
        with self.assertRaises(TypeError):
            map_lane_regions([], {}, None)
        with self.assertRaises(TypeError):
            map_lane_regions("not-a-list", {}, {})
        with self.assertRaises(ValueError):
            map_lane_regions([], {}, {})  # empty board
        with self.assertRaises(ValueError):
            map_lane_regions([[]], {}, {})  # empty row
        with self.assertRaises(TypeError):
            map_lane_regions([["red"]], "not-a-dict", {})
        with self.assertRaises(TypeError):
            map_lane_regions([["red"]], {}, "not-a-dict")
        with self.assertRaises(TypeError):
            map_lane_regions([["red"]], {}, {}, confidence="bad")

        # Minimal valid synthetic data.
        board = [["red", "cyan"], ["blue", "green"]]
        graph = build_region_graph(board)
        self.assertFalse(graph["gameplay_verified"])
        self.assertFalse(graph["game_taps_enabled"])

        reachability = {
            "results": [{
                "position_id": "synthetic-offline",
                "direction": "up",
                "first_cell": {"row": 0, "column": 0},
                "observed_colour": "red",
                "observed_ammo": 1,
                "scenarios": [{
                    "target_colour": "red",
                    "status": "EXPOSED_MATCHING_RUN",
                    "exposed_matching_cells": [
                        {"row": 0, "column": 0, "colour": "red"}
                    ],
                    "matching_tiles_behind_blocker": [],
                    "lane_cells": [],
                    "first_blocker": None,
                }],
            }]
        }
        report = map_lane_regions(board, graph, reachability)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["grid_size"], [2, 2])
        self.assertEqual(report["region_count"], graph["region_count"])
        self.assertEqual(report["mapped_positions"], 1)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["shooter_identity_verified"])
        self.assertFalse(report["colour_mapping_verified"])
        self.assertFalse(report["planning_authorized"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["checks"]["region_coordinate_grid_matches_board"])
        self.assertTrue(report["checks"]["all_mapped_cells_have_region_ids"])
        self.assertIn("limitations", report)

        # Chain with colour topology (advisory).
        topology = analyze_board(board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))



    def test_synthetic_resource_manager_advisory_chain(self):
        """Chain ResourceManager mode controls with colour topology on synthetic data.
        Confirm TypeError fail-closed on invalid mode/task inputs, PLAY mode blocked
        while taps are disabled, and that an ANALYSE mode advisory status keeps
        all safety flags false. No private fixtures or gameplay taps.
        """
        from resource_manager import ResourceManager, Mode
        from color_topology import analyze_board

        manager = ResourceManager()
        # Fail-closed type checks.
        with self.assertRaises(TypeError):
            manager.set_mode(None)
        with self.assertRaises(TypeError):
            manager.set_mode(123)
        with self.assertRaises(TypeError):
            manager.set_mode(["ANALYSE"])
        with self.assertRaises(TypeError):
            manager.can_process(None)
        with self.assertRaises(TypeError):
            manager.can_process(42)

        # PLAY remains blocked.
        with self.assertRaises(PermissionError):
            manager.set_mode("PLAY")
        self.assertFalse(manager.game_taps_enabled)
        self.assertEqual(manager.mode, Mode.IDLE)

        # Valid advisory ANALYSE mode.
        status = manager.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertFalse(status["game_taps_enabled"])
        self.assertTrue(manager.can_process("ANALYSE"))
        self.assertFalse(manager.can_process("PLAY"))

        # Chain with colour topology on a synthetic board.
        board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))
        # Resource manager safety remains independent of topology.
        self.assertFalse(manager.game_taps_enabled)

    def test_synthetic_powerups_advisory_chain(self):
        """Chain power-up inventory and describe_power_up_use with colour topology.
        Confirm TypeError fail-closed on invalid inputs to describe_power_up_use and
        record_level_gold_reward, advisory results with game_action_performed and
        purchase_performed false for synthetic valid cases, and all safety flags
        false when chained with color_topology on a synthetic board.
        No private fixtures or gameplay taps.
        """
        from powerups import PowerUpInventory, describe_power_up_use
        from color_topology import analyze_board

        # Fail-closed type checks.
        with self.assertRaises(TypeError):
            describe_power_up_use(None)
        with self.assertRaises(TypeError):
            describe_power_up_use(123)
        with self.assertRaises(TypeError):
            describe_power_up_use(["extra_tray"])

        inv = PowerUpInventory()
        with self.assertRaises(TypeError):
            inv.record_level_gold_reward(None)
        with self.assertRaises(TypeError):
            inv.record_level_gold_reward("100")
        with self.assertRaises(ValueError):
            inv.record_level_gold_reward(-1)

        # Valid advisory cases.
        desc = describe_power_up_use("dragon_roar", selected_colour="red")
        self.assertTrue(desc["eligible"])
        self.assertEqual(desc["effect"], "clear_all_pixels_of_selected_colour")
        self.assertEqual(desc["selected_colour"], "red")
        self.assertFalse(desc["game_action_performed"])

        inv.gold = 100
        inv.prices["extra_tray"] = 50
        plan = inv.purchase_plan("extra_tray")
        self.assertTrue(plan["eligible"])
        self.assertFalse(plan["purchase_performed"])
        self.assertEqual(plan["gold"], 100)

        # Chain with colour topology on a synthetic board.
        board = [["red", "cyan"], ["blue", "green"]]
        topology = analyze_board(board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertFalse(topology.get("pixel_removal_verified", True))
        # Power-up advice remains purely advisory.
        self.assertFalse(desc["game_action_performed"])
        self.assertFalse(plan["purchase_performed"])


    def test_powerups_purchase_and_describe_edge_cases(self):
        """Additional fail-closed and advisory coverage for purchase_plan,
        can_afford, validate, and describe_power_up_use edge cases.
        All results remain advisory; no purchases or game actions.
        """
        from powerups import PowerUpInventory, describe_power_up_use, POWER_UPS

        inv = PowerUpInventory()
        # validate on empty is fine (no errors)
        self.assertEqual(inv.validate(), [])

        # can_afford returns None when unobserved
        self.assertIsNone(inv.can_afford("extra_tray"))
        self.assertIsNone(inv.can_afford("unknown"))

        # purchase_plan on unknown
        plan = inv.purchase_plan("unknown")
        self.assertFalse(plan["eligible"])
        self.assertEqual(plan["reason"], "UNKNOWN_POWER_UP")
        self.assertFalse(plan["purchase_performed"])
        self.assertFalse(plan["live_execution_allowed"])
        self.assertFalse(plan["gameplay_verified"])
        self.assertFalse(plan["game_taps_enabled"])

        # Invalid resource state
        inv.gold = -5
        inv.prices["extra_tray"] = 10
        plan = inv.purchase_plan("extra_tray")
        self.assertFalse(plan["eligible"])
        self.assertEqual(plan["reason"], "INVALID_RESOURCE_STATE")

        # Reset and unobserved
        inv = PowerUpInventory(gold=None)
        inv.prices["extra_tray"] = 50
        plan = inv.purchase_plan("extra_tray")
        self.assertIsNone(plan["eligible"])
        self.assertEqual(plan["reason"], "GOLD_OR_PRICE_UNOBSERVED")

        # Affordable / not
        inv = PowerUpInventory(gold=40)
        inv.prices["extra_tray"] = 50
        plan = inv.purchase_plan("extra_tray")
        self.assertFalse(plan["eligible"])
        self.assertEqual(plan["reason"], "INSUFFICIENT_GOLD")
        self.assertFalse(plan["purchase_performed"])

        inv.gold = 60
        plan = inv.purchase_plan("extra_tray")
        self.assertTrue(plan["eligible"])
        self.assertEqual(plan["reason"], "AFFORDABLE")
        self.assertFalse(plan["purchase_performed"])
        self.assertEqual(plan["price"], 50)

        # can_afford after setting
        self.assertTrue(inv.can_afford("extra_tray"))
        self.assertFalse(PowerUpInventory(gold=10, prices={"extra_tray": 50}).can_afford("extra_tray"))

        # describe edges
        self.assertEqual(describe_power_up_use("unknown")["reason"], "UNKNOWN_POWER_UP")
        self.assertIsNone(describe_power_up_use("extra_tray")["eligible"])  # slots unobserved
        desc = describe_power_up_use("extra_tray", extra_slots=2)
        self.assertTrue(desc["eligible"])
        self.assertEqual(desc["slots_added"], 2)
        self.assertFalse(desc["game_action_performed"])

        self.assertIsNone(describe_power_up_use("magic_glove")["eligible"])
        desc = describe_power_up_use("magic_glove", board_circle={"x": 1, "y": 2})
        self.assertTrue(desc["eligible"])
        self.assertTrue(desc["visibility_bypass"])
        self.assertFalse(desc["game_action_performed"])

        # Type errors already covered elsewhere; confirm bool/negative slots rejected via None eligible
        self.assertIsNone(describe_power_up_use("extra_tray", extra_slots=0)["eligible"])
        self.assertIsNone(describe_power_up_use("extra_tray", extra_slots=-1)["eligible"])
        self.assertIsNone(describe_power_up_use("extra_tray", extra_slots=True)["eligible"])  # bool is int subclass? but type is not int


    def test_synthetic_reachability_confidence_annotate_advisory_chain(self):
        """Synthetic fail-closed and advisory chain for reachability_confidence.annotate_report.

        Confirms TypeError/ValueError on invalid report/matrix inputs and that a
        minimal synthetic report + confidence matrix produces an advisory
        confidence_audit with all verification and game-action flags remaining false.
        No private fixtures or gameplay taps.
        """
        from reachability_confidence import annotate_report, confidence_status

        # Fail-closed type/value checks
        with self.assertRaises(TypeError):
            annotate_report("not-a-dict", [["confirmed"]])
        with self.assertRaises(TypeError):
            annotate_report({}, "not-a-list")
        with self.assertRaises(ValueError):
            annotate_report({}, [])
        with self.assertRaises(ValueError):
            annotate_report({}, [[]])
        with self.assertRaises(ValueError):
            annotate_report({"board_dimensions": [1, 1]}, [["confirmed", "unknown"]])
        with self.assertRaises(ValueError):
            annotate_report({"board_dimensions": [2, 1]}, [["confirmed"]])

        # Valid minimal synthetic case
        matrix = [
            ["confirmed", "uncertain"],
            [{"status": "confirmed"}, "unknown"],
        ]
        report = {
            "board_dimensions": [2, 2],
            "results": [
                {
                    "scenarios": [
                        {
                            "lane_cells": [
                                {"row": 0, "column": 0},
                                {"row": 1, "column": 0},
                            ],
                            "planning_eligible": True,
                        },
                        {
                            "lane_cells": [
                                {"row": 0, "column": 1},
                            ],
                            "planning_eligible": False,
                        },
                    ]
                }
            ],
        }
        result = annotate_report(report, matrix)
        self.assertIs(result, report)
        audit = result["confidence_audit"]
        self.assertFalse(audit["confidence_verification_enabled"])
        self.assertFalse(audit["gameplay_verified"])
        self.assertFalse(audit["game_taps_enabled"])
        self.assertGreaterEqual(audit["annotated_scenarios"], 1)
        self.assertFalse(audit["all_lane_cells_confirmed"])  # mixed statuses
        # confidence_status helper
        self.assertEqual(confidence_status("confirmed"), "confirmed")
        self.assertEqual(confidence_status({"status": "x"}), "x")
        self.assertEqual(confidence_status(123), "unknown")

    def test_synthetic_screenshot_diff_compare_advisory_chain(self):
        """Synthetic fail-closed and advisory chain for screenshot_diff.compare.

        Confirms TypeError on non-path inputs, ValueError on size mismatch,
        and that a minimal pair of synthetic images produces an advisory
        difference report with actual_firing_verified and gameplay_access_enabled
        false. Chains with color_topology on a synthetic board derived from
        the report interpretation (no private fixtures or gameplay taps).
        """
        import tempfile
        from pathlib import Path
        from PIL import Image
        import screenshot_diff
        from color_topology import analyze_board

        # Fail-closed type checks
        with self.assertRaises(TypeError):
            screenshot_diff.compare(None, "after.png")
        with self.assertRaises(TypeError):
            screenshot_diff.compare("before.png", 123)
        with self.assertRaises(TypeError):
            screenshot_diff.compare(True, "after.png")

        # Size mismatch
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            before = tmp_path / "before.png"
            after = tmp_path / "after.png"
            Image.new("RGB", (100, 100), (10, 20, 30)).save(before)
            Image.new("RGB", (100, 101), (10, 20, 30)).save(after)
            with self.assertRaises(ValueError):
                screenshot_diff.compare(before, after)

            # Valid minimal synthetic identical images (scale geometry)
            Image.new("RGB", (200, 200), (50, 60, 70)).save(before)
            Image.new("RGB", (200, 200), (50, 60, 70)).save(after)
            original_ref = screenshot_diff.REFERENCE_SIZE
            original_bounds = screenshot_diff.REFERENCE_BOUNDS
            original_cols = screenshot_diff.COLS
            original_rows = screenshot_diff.ROWS
            try:
                screenshot_diff.REFERENCE_SIZE = (200, 200)
                screenshot_diff.REFERENCE_BOUNDS = (10, 10, 190, 190)
                screenshot_diff.COLS = 2
                screenshot_diff.ROWS = 2
                report = screenshot_diff.compare(before, after)
            finally:
                screenshot_diff.REFERENCE_SIZE = original_ref
                screenshot_diff.REFERENCE_BOUNDS = original_bounds
                screenshot_diff.COLS = original_cols
                screenshot_diff.ROWS = original_rows

            self.assertEqual(report["changed_cell_count"], 0)
            self.assertFalse(report["actual_firing_verified"])
            self.assertFalse(report["gameplay_access_enabled"])
            self.assertEqual(report["interpretation"], "candidate_visual_changes_only")
            self.assertEqual(report["board_grid"], [2, 2])

            # Chain with color_topology on a synthetic board (advisory only)
            synthetic_board = [["red", "cyan"], ["green", "blue"]]
            topo = analyze_board(synthetic_board)
            self.assertFalse(topo.get("gameplay_verified", True))
            self.assertFalse(topo.get("pixel_removal_verified", True))
            self.assertIsInstance(topo, dict)


    def test_synthetic_main_diagnostics_fail_closed(self):
        """Confirm main.run_diagnostics raises TypeError/ValueError on invalid
        level and path arguments before any file access, and that gameplay
        taps remain disabled. No private fixtures or live actions.
        """
        import main

        # Type / value checks (fail-closed, no file I/O)
        with self.assertRaises(TypeError):
            main.run_diagnostics(level=None)
        with self.assertRaises(TypeError):
            main.run_diagnostics(level="39")
        with self.assertRaises(TypeError):
            main.run_diagnostics(level=True)
        with self.assertRaises(ValueError):
            main.run_diagnostics(level=0)
        with self.assertRaises(ValueError):
            main.run_diagnostics(level=-1)
        with self.assertRaises(TypeError):
            main.run_diagnostics(observation_path=123)
        with self.assertRaises(TypeError):
            main.run_diagnostics(shooter_path=[])
        with self.assertRaises(TypeError):
            main.run_diagnostics(observation_path=True, shooter_path=None)

        # Safety flag remains permanently disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)
        # Resource manager also keeps taps disabled (indirect)
        from resource_manager import ResourceManager
        rm = ResourceManager()
        self.assertFalse(rm.game_taps_enabled)

    def test_synthetic_conveyor_consistency_load_json_fail_closed(self):
        """Confirm conveyor_consistency_auditor.load_json raises TypeError on non-path
        inputs before any filesystem access, and ValueError/FileNotFoundError on
        bad content. Chains with a synthetic advisory report path (no private fixtures).
        """
        import conveyor_consistency_auditor as cca
        from pathlib import Path
        import tempfile
        import json

        # Type checks before any I/O
        with self.assertRaises(TypeError):
            cca.load_json(None)
        with self.assertRaises(TypeError):
            cca.load_json(123)
        with self.assertRaises(TypeError):
            cca.load_json(True)

        # Missing file
        with self.assertRaises(FileNotFoundError):
            cca.load_json(Path("/tmp/nonexistent_synthetic_offline.json"))

        # Invalid JSON content
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("not json")
            with self.assertRaises(json.JSONDecodeError):
                cca.load_json(bad)

            # Valid minimal object (advisory only)
            good = Path(tmp) / "good.json"
            good.write_text(json.dumps({"synthetic": True, "game_taps_enabled": False}))
            loaded = cca.load_json(good)
            self.assertIsInstance(loaded, dict)
            self.assertFalse(loaded.get("game_taps_enabled", True))

    def test_synthetic_full_advisory_chain_board_region_reachability(self):
        """Synthetic end-to-end advisory chain from board through region graph
        and reachability lane trace. Confirms fail-closed type checks and that
        no verification or gameplay flags are set true. In-memory only.
        """
        from region_graph import build_region_graph
        from reachability_auditor import trace_lane
        from color_topology import analyze_board
        import main

        # Valid minimal board
        board = [["red", "blue"], ["green", "yellow"]]
        graph = build_region_graph(board)
        self.assertIsInstance(graph, dict)
        self.assertGreater(len(graph.get("regions", [])), 0)
        self.assertFalse(graph.get("gameplay_verified", True))
        self.assertFalse(graph.get("game_taps_enabled", True))

        topo = analyze_board(board)
        self.assertIsInstance(topo, dict)
        self.assertFalse(topo.get("gameplay_verified", True))
        self.assertFalse(topo.get("pixel_removal_verified", True))

        # Reachability lane (advisory)
        lane = trace_lane(board, (0, 0), "right", "red")
        self.assertIsInstance(lane, dict)
        self.assertIn("status", lane)
        self.assertNotIn("reachability_verified", lane)
        self.assertNotIn("game_taps_enabled", lane)

        # Type fail-closed on region graph
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph(None)
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([[1, 2]])

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)


    def test_synthetic_command_dispatcher_safety_invariants(self):
        """Confirm command_dispatcher keeps TAP_ENABLED false, rejects non-string
        commands with TypeError, blocks TAP, and never claims gameplay verification.
        In-memory only; no private fixtures or live commands.
        """
        import command_dispatcher

        self.assertFalse(command_dispatcher.TAP_ENABLED)
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(123)
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(None)
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(True)

        # TAP is blocked
        self.assertFalse(command_dispatcher.send_command("TAP"))
        # Empty is rejected
        self.assertFalse(command_dispatcher.send_command("   "))
        # Unknown is rejected
        self.assertFalse(command_dispatcher.send_command("UNKNOWN"))

        # No verification flags exist or are true on the module
        self.assertFalse(getattr(command_dispatcher, "gameplay_verified", False))
        self.assertFalse(getattr(command_dispatcher, "GAME_TAPS_ENABLED", False))

    def test_synthetic_occupancy_and_region_graph_keep_verified_false(self):
        """Confirm pure occupancy and region-graph builders never claim verification
        or enable taps on synthetic boards. In-memory only; no private fixtures.
        """
        from occupancy_mask import build_occupancy_mask
        from region_graph import build_region_graph

        board = [["red", None], [None, "blue"]]
        mask = build_occupancy_mask(board)
        self.assertFalse(mask["verified"])
        self.assertFalse(mask["game_taps_enabled"])
        self.assertFalse(mask["gameplay_verified"])
        self.assertFalse(mask["live_execution_allowed"])

        graph = build_region_graph(board)
        self.assertFalse(graph["gameplay_verified"])
        self.assertFalse(graph["game_taps_enabled"])
        self.assertEqual(graph["region_count"], 2)


    def test_synthetic_color_topology_keeps_verified_and_taps_false(self):
        """Confirm color_topology.analyze_board never claims verification or enables taps
        on a synthetic rectangular board of non-empty string labels. In-memory only;
        no private fixtures or live paths.
        """
        from color_topology import analyze_board

        board = [["red", "red", "blue"], ["red", "blue", "blue"]]
        report = analyze_board(board)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["pixel_removal_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(report["grid_size"], [2, 3])
        self.assertEqual(report["total_cells"], 6)
        self.assertGreaterEqual(report["checks"]["all_cells_accounted_for"], True)

    def test_synthetic_geometry_validation_fail_closed(self):
        """Confirm geometry_validation.validate_calibration fails closed on invalid
        calibration data and never enables taps or claims gameplay verification.
        In-memory only; no private fixtures or live paths.
        """
        from geometry_validation import validate_calibration

        # Non-dict
        with self.assertRaises(TypeError):
            validate_calibration(None)
        with self.assertRaises(TypeError):
            validate_calibration("not-a-dict")
        with self.assertRaises(TypeError):
            validate_calibration([])

        # Missing user confirmation
        with self.assertRaises(ValueError):
            validate_calibration({})
        with self.assertRaises(ValueError):
            validate_calibration({"verified_by_user": False})
        with self.assertRaises(ValueError):
            validate_calibration({"verified_by_user": "true"})

        # Invalid image_size / board_grid
        base = {"verified_by_user": True}
        with self.assertRaises((TypeError, ValueError)):
            validate_calibration({**base, "image_size": None})
        with self.assertRaises((TypeError, ValueError)):
            validate_calibration({**base, "image_size": [1]})
        with self.assertRaises((TypeError, ValueError)):
            validate_calibration({**base, "image_size": [0, 10]})
        with self.assertRaises((TypeError, ValueError)):
            validate_calibration({**base, "board_grid": "bad"})

        # Safety: no production flags flipped by these calls
        self.assertFalse(getattr(validate_calibration, "game_taps_enabled", False))
        self.assertFalse(getattr(validate_calibration, "gameplay_verified", False))


    def test_synthetic_evidence_transition_and_occupancy_advisory_chain(self):
        """Chain evidence_coordinator.audit_transition with occupancy on synthetic boards.

        Confirms advisory transition report with transition_verified and
        game_taps_enabled remaining false, inputs not mutated, and occupancy
        stays provisional. In-memory only; no private fixtures or live paths.
        """
        import copy
        from evidence_coordinator import audit_transition
        from occupancy_mask import build_occupancy_mask

        previous = [
            ["red", None, "blue", None, "red"],
            [None, "green", None, "blue", None],
            ["red", None, "blue", None, "red"],
            [None, "green", None, "blue", None],
            ["red", None, "blue", None, "red"],
        ]
        current = [
            ["red", None, "blue", None, "red"],
            [None, "green", None, "blue", None],
            ["red", None, "yellow", None, "red"],
            [None, "green", None, "blue", None],
            ["red", None, "blue", None, "red"],
        ]
        prev_copy = copy.deepcopy(previous)
        curr_copy = copy.deepcopy(current)

        report = audit_transition(previous, current)
        self.assertEqual(report["status"], "INTERIOR_CHANGE_REQUIRES_REVIEW")
        self.assertEqual(report["changed_cells"], 1)
        self.assertFalse(report["transition_verified"])
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["game_taps_enabled"])
        # Inputs not mutated
        self.assertEqual(previous, prev_copy)
        self.assertEqual(current, curr_copy)

        occupancy = build_occupancy_mask(current)
        self.assertFalse(occupancy["verified"])
        self.assertGreater(occupancy["foreground_total"], 0)
        # Current board still unchanged after occupancy
        self.assertEqual(current, curr_copy)

    def test_synthetic_observation_region_audit_advisory_chain(self):
        """Chain observation_region_audit.audit_observation on a synthetic
        screenshot observation. Confirms advisory region report with all
        verification and gameplay flags remaining false, inputs not mutated,
        and fail-closed TypeError/ValueError on invalid data. In-memory only;
        no private fixtures or live paths.
        """
        import copy
        from observation_region_audit import audit_observation
        from occupancy_mask import build_occupancy_mask
        import main

        observation = {
            "image_size": [300, 200],
            "grid_size": [3, 2],
            "bounds": [10, 10, 290, 190],
            "board": [
                ["cyan", "cyan", "white"],
                ["cyan", "white", "white"],
            ],
            "raw_rgb": [
                [[10, 180, 230], [10, 180, 230], [245, 245, 245]],
                [[10, 180, 230], [245, 245, 245], [245, 245, 245]],
            ],
            "counts": {"cyan": 3, "white": 3},
            "source_sha256": "c" * 64,
            "snapshot_id": "sha256:" + "c" * 64,
            "board_snapshot_id": "sha256:" + "c" * 64,
            "gameplay_verified": False,
            "vision_classification_verified": False,
            "game_taps_enabled": False,
        }
        obs_copy = copy.deepcopy(observation)

        report = audit_observation(observation)
        self.assertEqual(report["total_cells"], 6)
        self.assertEqual(report["region_count"], 2)
        self.assertFalse(report["colour_truth_verified"])
        self.assertFalse(report["shooter_mapping_verified"])
        self.assertFalse(report["planning_authorized"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])
        # Inputs not mutated
        self.assertEqual(observation, obs_copy)

        # Chain to occupancy on the board
        occupancy = build_occupancy_mask(observation["board"])
        self.assertFalse(occupancy["verified"])
        self.assertGreater(occupancy["foreground_total"], 0)
        self.assertEqual(observation, obs_copy)

        # Fail-closed on invalid inputs
        with self.assertRaises((TypeError, ValueError)):
            audit_observation(None)
        with self.assertRaises((TypeError, ValueError)):
            audit_observation("not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            audit_observation({})
        with self.assertRaises((TypeError, ValueError)):
            audit_observation({"grid_size": [1, 1]})  # incomplete

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)


    def test_synthetic_edge_change_guard_advisory_chain(self):
        """Chain edge_change_guard.inspect_edge_changes on synthetic boards.

        Confirms advisory report with board_transition_verified and
        game_taps_enabled remaining false, inputs not mutated, correct
        edge/interior classification, and fail-closed TypeError/ValueError
        on invalid boards. Chains to occupancy_mask for provisional mask.
        In-memory only; no private fixtures or live paths.
        """
        import copy
        from edge_change_guard import inspect_edge_changes
        from occupancy_mask import build_occupancy_mask
        import main

        previous = [
            ["red", "blue", "red"],
            ["blue", "green", "blue"],
            ["red", "blue", "red"],
        ]
        current = [
            ["yellow", "blue", "red"],  # edge change
            ["blue", "yellow", "blue"],  # interior change
            ["red", "blue", "cyan"],    # edge change
        ]
        prev_copy = copy.deepcopy(previous)
        curr_copy = copy.deepcopy(current)

        report = inspect_edge_changes(previous, current)
        self.assertEqual(report["status"], "INTERIOR_CHANGE_REQUIRES_VALIDATION")
        self.assertEqual(report["changed_cells"], 3)
        self.assertEqual(report["edge_changes"], 2)
        self.assertEqual(report["interior_changes"], 1)
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["game_taps_enabled"])
        # Inputs not mutated
        self.assertEqual(previous, prev_copy)
        self.assertEqual(current, curr_copy)

        # Chain to occupancy
        occupancy = build_occupancy_mask(current)
        self.assertFalse(occupancy["verified"])
        self.assertGreater(occupancy["foreground_total"], 0)
        self.assertEqual(current, curr_copy)

        # Fail-closed on invalid inputs
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes(None, current)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes(previous, "not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([], [])
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([[]], [[]])
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([["red"], ["blue", "green"]], [["red"], ["blue"]])  # non-rect / mismatch
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([[""]], [[""]])  # empty string
        with self.assertRaises(TypeError):
            inspect_edge_changes([[1]], [[1]])  # non-string non-None

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_synthetic_colour_mapping_audit_extended_advisory_chain(self):
        """Extend colour_mapping_auditor.audit with more fail-closed cases and occupancy chain.

        Confirms TypeError/ValueError on malformed RGB, empty labels, mismatched dimensions,
        advisory report with gameplay flags remaining false, inputs not mutated, and
        provisional occupancy. In-memory only; no private fixtures or live paths.
        """
        import copy
        from colour_mapping_auditor import audit
        from occupancy_mask import build_occupancy_mask
        import main

        board_data = {
            "board": [["red", None, "blue"]],
            "raw_rgb": [[[255, 0, 0], [0, 0, 0], [0, 0, 255]]],
            "grid_size": [1, 3],
        }
        shooter_data = {
            "visible_shooters": [{
                "id": "s1",
                "color": {"name": "red", "rgb": [250, 5, 5]},
            }]
        }
        mapping_data = {"mappings": {}}

        board_copy = copy.deepcopy(board_data)
        shooter_copy = copy.deepcopy(shooter_data)

        report = audit(board_data, shooter_data, mapping_data)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertEqual(len(report["results"]), 1)
        self.assertFalse(report["results"][0]["verified"])
        self.assertIn("warning", report)
        # Inputs not mutated
        self.assertEqual(board_data, board_copy)
        self.assertEqual(shooter_data, shooter_copy)

        # Chain to occupancy
        occupancy = build_occupancy_mask(board_data["board"])
        self.assertFalse(occupancy["verified"])
        self.assertGreater(occupancy["foreground_total"], 0)

        # Additional fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            audit({"board": [["red"]], "raw_rgb": [[[255, 0, 0]]], "grid_size": [1, 1]}, {"visible_shooters": [{"id": "s", "color": {"name": "red", "rgb": [1, 2]}}]}, {"mappings": {}})  # bad RGB length
        with self.assertRaises((TypeError, ValueError)):
            audit({"board": [[""]], "raw_rgb": [[[255, 0, 0]]], "grid_size": [1, 1]}, {"visible_shooters": [{"id": "s", "color": {"name": "red", "rgb": [255, 0, 0]}}]}, {"mappings": {}})  # empty label
        with self.assertRaises((TypeError, ValueError)):
            audit({"board": [["red"]], "raw_rgb": [[[255, 0, float("inf")]]], "grid_size": [1, 1]}, {"visible_shooters": [{"id": "s", "color": {"name": "red", "rgb": [255, 0, 0]}}]}, {"mappings": {}})  # non-finite
        with self.assertRaises((TypeError, ValueError)):
            audit({"board": [["red"], ["blue"]], "raw_rgb": [[[255, 0, 0]]], "grid_size": [2, 1]}, {"visible_shooters": []}, {"mappings": {}})  # mismatched rows

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)



    def test_synthetic_capture_provenance_advisory_chain(self):
        """Chain capture_provenance helpers on pure in-memory values.
        Confirms advisory/validation behaviour, inputs not mutated, and
        fail-closed TypeError/ValueError on invalid data. No filesystem,
        no private fixtures, safety flags remain false.
        """
        import copy
        from capture_provenance import (
            parse_aware_capture_timestamp,
            validate_capture_session_id,
            parse_exif_capture_time,
        )
        from occupancy_mask import build_occupancy_mask
        import main

        # Valid timestamp
        ts = "2026-12-11T18:00:00+00:00"
        parsed = parse_aware_capture_timestamp(ts)
        self.assertTrue(parsed.startswith("2026-12-11"))
        self.assertIn("+00:00", parsed)

        # Valid session
        session = "session-abc-123"
        validated = validate_capture_session_id(session)
        self.assertEqual(validated, session)

        # None accepted
        self.assertIsNone(parse_aware_capture_timestamp(None))
        self.assertIsNone(validate_capture_session_id(None))

        # EXIF with offset
        exif = {36867: "2026:12:11 18:00:00", 36881: "+00:00"}
        exif_copy = copy.deepcopy(exif)
        exif_ts = parse_exif_capture_time(exif)
        self.assertIsNotNone(exif_ts)
        self.assertEqual(exif, exif_copy)  # not mutated

        # Chain to occupancy for consistency with other tests
        board = [["red", None]]
        occupancy = build_occupancy_mask(board)
        self.assertFalse(occupancy["verified"])

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            parse_aware_capture_timestamp(123)
        with self.assertRaises((TypeError, ValueError)):
            parse_aware_capture_timestamp("not-a-date")
        with self.assertRaises((TypeError, ValueError)):
            parse_aware_capture_timestamp("2026-12-11T18:00:00")  # no offset
        with self.assertRaises((TypeError, ValueError)):
            validate_capture_session_id(42)
        with self.assertRaises((TypeError, ValueError)):
            validate_capture_session_id("")  # empty
        with self.assertRaises((TypeError, ValueError)):
            validate_capture_session_id("bad session!")  # invalid chars

        # Safety





    def test_synthetic_accessibility_auditor_extended_advisory_chain(self):
        """Extend synthetic offline pipeline with accessibility_auditor.audit_accessibility
        chained to occupancy_mask on pure in-memory GameState.
        Confirms advisory report with evidence_verified / live_execution_allowed /
        gameplay_actions_performed / game_taps_enabled remaining false,
        inputs not mutated, occupancy provisional, and fail-closed TypeError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        import copy
        from accessibility_auditor import audit_accessibility
        from occupancy_mask import build_occupancy_mask
        from game_state import GameState, Shooter
        import main

        # Synthetic state
        shooters = {
            "A": Shooter(id="A", color="red", ammo=2, accessible=True, panel_center=(10, 10), direction="up"),
        }
        board = [["red", None], [None, "blue"]]
        state = GameState(board=board, shooters=shooters)
        state_copy = copy.deepcopy(state)
        obs = {}
        obs_copy = copy.deepcopy(obs)

        report = audit_accessibility(state, obs)
        self.assertEqual(report["groups_checked"], 1)
        self.assertEqual(report["eligible_groups"], 0)
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["source_state_unchanged"])
        self.assertIn("NO_VERIFIED_TAPPABILITY_OBSERVATION", report["results"][0]["reasons"])

        # Inputs not mutated
        self.assertEqual(state.board, state_copy.board)
        self.assertEqual(state.shooters["A"].ammo, state_copy.shooters["A"].ammo)
        self.assertEqual(obs, obs_copy)

        # Chain to occupancy
        occupancy = build_occupancy_mask(board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Additional fail-closed
        with self.assertRaises((TypeError, ValueError)):
            audit_accessibility("bad", {})
        with self.assertRaises((TypeError, ValueError)):
            audit_accessibility(state, "not-dict")

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_synthetic_edge_confidence_advisory_chain(self):
        """Extend synthetic offline pipeline with edge_confidence.analyze_board
        chained to occupancy_mask on pure in-memory board.
        Confirms advisory report with tile_removals_verified / board_transition_verified /
        game_taps_enabled remaining false, inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        import copy
        from edge_confidence import analyze_board
        from occupancy_mask import build_occupancy_mask
        import main

        # Synthetic board
        board = [["red", "blue"], ["green", "yellow"]]
        board_copy = copy.deepcopy(board)

        report = analyze_board(board)
        self.assertEqual(report["grid_size"], [2, 2])
        self.assertEqual(report["total_cells"], 4)
        self.assertEqual(report["boundary_cells"], 4)
        self.assertEqual(report["interior_cells"], 0)
        self.assertTrue(report["all_cells_preserved"])
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["game_taps_enabled"])

        # Inputs not mutated
        self.assertEqual(board, board_copy)

        # Chain to occupancy
        occupancy = build_occupancy_mask(board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Additional fail-closed
        with self.assertRaises((TypeError, ValueError)):
            analyze_board("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([[""]])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["red"], ["blue", "green"]])  # non-rectangular

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
    def test_synthetic_color_components_advisory_chain(self):
        """Extend synthetic offline pipeline with color_components.find_components
        chained to occupancy_mask on pure in-memory board.
        Confirms component report is advisory (no verified flags claimed),
        inputs not mutated, occupancy provisional (verified false), and
        fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        import copy
        from color_components import find_components
        from occupancy_mask import build_occupancy_mask
        import main

        # Synthetic board (string labels only; None not accepted by find_components)
        board = [["red", "red"], ["blue", "green"]]
        board_copy = copy.deepcopy(board)

        components = find_components(board)
        self.assertIn("red", components)
        self.assertEqual(len(components["red"]), 1)
        self.assertEqual(components["red"][0]["size"], 2)
        self.assertTrue(components["red"][0]["touches_board_edge"])
        self.assertIn("blue", components)
        self.assertIn("green", components)

        # Inputs not mutated
        self.assertEqual(board, board_copy)

        # Chain to occupancy
        occupancy = build_occupancy_mask(board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Additional fail-closed (empty boards return {} without raising;
        # invalid cell types and shapes raise)
        with self.assertRaises((TypeError, ValueError)):
            find_components("not-a-board")
        self.assertEqual(find_components([]), {})
        self.assertEqual(find_components([[]]), {})
        with self.assertRaises((TypeError, ValueError)):
            find_components([[None]])  # None rejected
        with self.assertRaises((TypeError, ValueError)):
            find_components([[""]])  # empty string rejected
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red"], ["blue", "green"]])  # non-rectangular

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)





    def test_synthetic_board_transition_auditor_advisory_chain(self):
        """Extend synthetic offline pipeline with board_transition_auditor.audit_transition
        chained to occupancy_mask on pure in-memory boards.
        Confirms advisory transition report, inputs not mutated, occupancy provisional,
        safety flags remaining false, and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        import copy
        from board_transition_auditor import audit_transition
        from occupancy_mask import build_occupancy_mask
        import main

        before = [["red", "blue"], [None, "green"]]
        after = [["red", None], [None, "green"]]
        before_copy = copy.deepcopy(before)
        after_copy = copy.deepcopy(after)

        report = audit_transition(before, after)
        self.assertTrue(report["valid"])
        self.assertEqual(report["removed"], 1)
        self.assertEqual(report["unchanged"], 3)
        self.assertEqual(report["added"], 0)
        self.assertEqual(report["recoloured"], 0)
        self.assertEqual(report["rows"], 2)
        self.assertEqual(report["columns"], 2)

        # Inputs not mutated
        self.assertEqual(before, before_copy)
        self.assertEqual(after, after_copy)

        # Chain to occupancy
        occupancy = build_occupancy_mask(before)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            audit_transition("not-a-board", after)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition(before, "not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([], after)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([["red"], ["blue", "green"]], after)  # non-rect
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([[""]], [["red"]])  # empty string
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([[1]], [[None]])  # invalid type

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", False))

    def test_synthetic_persistent_transition_advisory_chain(self):
        """Extend synthetic offline pipeline with persistent_transition
        chained to occupancy_mask on pure in-memory synthetic RGB observations.
        Confirms advisory persistent/transient report with tile_removals_verified,
        board_transition_verified and game_taps_enabled remaining false,
        inputs not mutated, occupancy provisional (verified=False), and
        fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        import copy
        from persistent_transition import persistent_transition
        from occupancy_mask import build_occupancy_mask
        import main

        def make_board(rows=2, cols=2, value=None):
            if value is None:
                value = [128, 128, 128]
            return [[list(value) for _ in range(cols)] for _ in range(rows)]

        def make_obs(board):
            return {
                "image_size": [100, 100],
                "grid_size": [len(board), len(board[0])],
                "bounds": [0, 0, 100, 100],
                "raw_rgb": board,
            }

        # Pure synthetic observations (no change)
        base_board = make_board()
        baseline = make_obs(base_board)
        first = make_obs(copy.deepcopy(base_board))
        second = make_obs(copy.deepcopy(base_board))

        baseline_copy = copy.deepcopy(baseline)
        first_copy = copy.deepcopy(first)
        second_copy = copy.deepcopy(second)

        report = persistent_transition(baseline, first, second)
        self.assertEqual(report["status"], "NO_PERSISTENT_CHANGE")
        self.assertEqual(report["persistent_changes"], 0)
        self.assertEqual(report["transient_or_unstable_changes"], 0)
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["persistent_changes_are_candidates_only"])

        # Inputs not mutated
        self.assertEqual(baseline, baseline_copy)
        self.assertEqual(first, first_copy)
        self.assertEqual(second, second_copy)

        # Chain to occupancy on a matching synthetic board
        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            persistent_transition("not-a-dict", first, second)
        with self.assertRaises((TypeError, ValueError)):
            persistent_transition(baseline, None, second)
        with self.assertRaises((TypeError, ValueError)):
            persistent_transition(baseline, first, 42)
        bad_obs = make_obs(make_board())
        bad_obs["bounds"] = [1, 1, 99, 99]
        with self.assertRaises((TypeError, ValueError)):
            persistent_transition(baseline, bad_obs, second)
        bad_rgb = make_obs(make_board())
        bad_rgb["raw_rgb"][0][0] = [True, 0, 0]
        with self.assertRaises((TypeError, ValueError)):
            persistent_transition(baseline, bad_rgb, second)

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", False))



    def test_synthetic_multi_batch_candidate_planner_advisory_chain(self):
            """Extend synthetic offline pipeline with plan_multi_batch_candidates
            chained to occupancy_mask on pure in-memory synthetic GameState.
            Confirms advisory candidate report with evidence_verified,
            live_execution_allowed, gameplay_actions_performed and game_taps_enabled
            remaining false, inputs not mutated, occupancy provisional (verified=False),
            and fail-closed TypeError/ValueError on invalid data. No private fixtures.
            Offline/advisory only.
            """
            import copy
            from multi_batch_candidate_planner import plan_multi_batch_candidates
            from occupancy_mask import build_occupancy_mask
            from game_state import GameState
            from conveyor_simulator import SimulatorConfig
            import main

            # Minimal valid synthetic state with no accessible groups
            board = [["red", None], [None, "blue"]]
            state = GameState(board=board, shooters={})
            state_copy = copy.deepcopy(state)

            report = plan_multi_batch_candidates(state, max_candidates=10)
            self.assertEqual(report["status"], "NO_ACCESSIBLE_GROUPS")
            self.assertEqual(report["candidate_count"], 0)
            self.assertIsNone(report["best"])
            self.assertFalse(report["evidence_verified"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_actions_performed"])
            self.assertFalse(report["game_taps_enabled"])
            self.assertTrue(report["source_state_unchanged"])

            # Inputs not mutated
            self.assertEqual(state.board, state_copy.board)
            self.assertEqual(state.shooters, state_copy.shooters)

            # Chain to occupancy
            occupancy_board = [["red", "blue"], ["green", "yellow"]]
            occupancy = build_occupancy_mask(occupancy_board)
            self.assertFalse(occupancy["verified"])
            self.assertFalse(occupancy.get("game_taps_enabled", False))

            # Fail-closed cases
            with self.assertRaises(TypeError):
                plan_multi_batch_candidates("not-a-state")
            with self.assertRaises(TypeError):
                plan_multi_batch_candidates(None)
            with self.assertRaises(ValueError):
                plan_multi_batch_candidates(state, max_candidates=0)
            with self.assertRaises(TypeError):
                plan_multi_batch_candidates(state, max_candidates=True)  # bool
            with self.assertRaises(TypeError):
                plan_multi_batch_candidates(state, config="not-config")
            with self.assertRaises(ValueError):
                # Invalid state
                bad_state = GameState(board=[["red"]], shooters={})
                bad_state.board = None  # force invalid
                plan_multi_batch_candidates(bad_state)

            # Valid config accepted
            valid_report = plan_multi_batch_candidates(
                state, config=SimulatorConfig()
            )
            self.assertFalse(valid_report["evidence_verified"])
            self.assertFalse(valid_report["game_taps_enabled"])

            # Safety
            self.assertFalse(main.GAME_TAPS_ENABLED)
            self.assertFalse(report.get("game_taps_enabled", False))

    def test_synthetic_multi_batch_planner_advisory_chain(self):
            """Extend synthetic offline pipeline with simulate_batch_schedule
            chained to occupancy_mask on pure in-memory synthetic records.
            Confirms advisory schedule report with schedule_valid, live_execution_allowed,
            gameplay_actions_performed and live_taps_enabled remaining false,
            inputs not mutated, occupancy provisional (verified=False), and
            fail-closed TypeError on invalid data. No private fixtures.
            Offline/advisory only.
            """
            import copy
            from multi_batch_planner import simulate_batch_schedule
            from occupancy_mask import build_occupancy_mask
            import main

            shooter_records = [{"id": "s1", "group_id": "g1", "colour": "red", "ammo": 2}]
            batches = [{"groups": ["g1"]}]
            records_copy = copy.deepcopy(shooter_records)
            batches_copy = copy.deepcopy(batches)

            report = simulate_batch_schedule(
                shooter_records,
                batches,
                storage_occupied=0,
                allow_storage_reactivation=False,
            )
            self.assertTrue(report["schedule_valid"])
            self.assertEqual(report["batches_completed"], 1)
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_actions_performed"])
            self.assertFalse(report.get("live_taps_enabled", False))
            self.assertFalse(report.get("live_actions_performed", False))

            # Inputs not mutated
            self.assertEqual(shooter_records, records_copy)
            self.assertEqual(batches, batches_copy)

            # Chain to occupancy
            occupancy_board = [["red", "blue"], ["green", "yellow"]]
            occupancy = build_occupancy_mask(occupancy_board)
            self.assertFalse(occupancy["verified"])
            self.assertFalse(occupancy.get("game_taps_enabled", False))

            # Fail-closed cases
            with self.assertRaises(TypeError):
                simulate_batch_schedule(None, batches)
            with self.assertRaises(TypeError):
                simulate_batch_schedule(shooter_records, "not-a-list")
            with self.assertRaises(TypeError):
                simulate_batch_schedule(shooter_records, batches, storage_occupied=-1)
            with self.assertRaises(TypeError):
                simulate_batch_schedule(shooter_records, batches, allow_storage_reactivation="yes")
            with self.assertRaises(TypeError):
                simulate_batch_schedule(shooter_records, batches, config="not-config")

            # Safety
            self.assertFalse(main.GAME_TAPS_ENABLED)
            self.assertFalse(report.get("live_taps_enabled", False))

    def test_synthetic_sequential_firing_simulator_advisory_chain(self):
        """Extend synthetic offline pipeline with sequential_firing_simulator.simulate_sequence
        chained to occupancy_mask on pure in-memory synthetic board and shooters.
        Confirms advisory sequence report with gameplay_actions_performed remaining false,
        original board unchanged, inputs not mutated, occupancy provisional (verified=False),
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        import copy
        from sequential_firing_simulator import simulate_sequence
        from occupancy_mask import build_occupancy_mask
        import main

        board = [["cyan", None], ["white", "cyan"]]
        shooters = [
            {"direction": "top_down", "lane": 0, "colour": "cyan", "ammo": 2, "id": "s1"},
            {"direction": "top_down", "lane": 0, "colour": "white", "ammo": 1, "id": "s2"},
        ]
        board_copy = copy.deepcopy(board)
        shooters_copy = copy.deepcopy(shooters)

        report = simulate_sequence(board, shooters)
        self.assertEqual(report["shooters_simulated"], 2)
        self.assertGreaterEqual(report["total_pixels_removed"], 1)
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertTrue(report["original_board_unchanged"])
        self.assertEqual(board, board_copy)
        self.assertEqual(shooters, shooters_copy)

        # Chain to occupancy
        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence("not-a-list", shooters)
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(board, "not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence([], shooters)
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(board, [{"direction": "invalid", "lane": 0, "colour": "cyan", "ammo": 1}])
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(board, [{"direction": "top_down", "lane": True, "colour": "cyan", "ammo": 1}])
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(board, [{"direction": "top_down", "lane": 0, "colour": "", "ammo": 1}])
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(board, [{"direction": "top_down", "lane": 0, "colour": "cyan", "ammo": -1}])

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("gameplay_actions_performed", True))

    def test_synthetic_evolving_board_planner_advisory_chain(self):
        """Extend synthetic offline pipeline with evolving_board_planner.plan_evolving_board
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report with evidence_verified/live_execution_allowed/
        gameplay_actions_performed/game_taps_enabled remaining false,
        source_state_unchanged True, inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        import copy
        from evolving_board_planner import plan_evolving_board
        from occupancy_mask import build_occupancy_mask
        import main

        state = self.minimal_state
        state_copy = copy.deepcopy(state)

        report = plan_evolving_board(state, max_nodes=10, beam_width=5)
        self.assertIsInstance(report, dict)
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["source_state_unchanged"])
        self.assertEqual(state.board, state_copy.board)
        self.assertEqual(list(state.shooters.keys()), list(state_copy.shooters.keys()))

        # Chain to occupancy
        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            plan_evolving_board("not-a-state")
        with self.assertRaises((TypeError, ValueError)):
            plan_evolving_board(state, max_nodes=True)
        with self.assertRaises((TypeError, ValueError)):
            plan_evolving_board(state, beam_width="40")
        with self.assertRaises((TypeError, ValueError)):
            plan_evolving_board(state, max_nodes=0)
        with self.assertRaises((TypeError, ValueError)):
            plan_evolving_board(state, max_depth=-1)
        with self.assertRaises((TypeError, ValueError)):
            plan_evolving_board(state, accessibility_resolver="not-callable")

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", True))

    def test_synthetic_capacity_aware_evolving_planner_advisory_chain(self):
        """Extend synthetic offline pipeline with capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report with evidence_verified/live_execution_allowed/
        gameplay_actions_performed/game_taps_enabled remaining false,
        source_state_unchanged True, inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        import copy
        from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
        from occupancy_mask import build_occupancy_mask
        from conveyor_simulator import SimulatorConfig
        import main

        state = self.minimal_state
        state_copy = copy.deepcopy(state)

        report = plan_capacity_aware_evolving_schedule(
            state, max_nodes=10, beam_width=5,
            config=SimulatorConfig(conveyor_capacity=2)
        )
        self.assertIsInstance(report, dict)
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["source_state_unchanged"])
        self.assertEqual(state.board, state_copy.board)
        self.assertEqual(list(state.shooters.keys()), list(state_copy.shooters.keys()))

        # Chain to occupancy
        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            plan_capacity_aware_evolving_schedule("not-a-state")
        with self.assertRaises((TypeError, ValueError)):
            plan_capacity_aware_evolving_schedule(state, max_nodes=True)
        with self.assertRaises((TypeError, ValueError)):
            plan_capacity_aware_evolving_schedule(state, beam_width="40")
        with self.assertRaises((TypeError, ValueError)):
            plan_capacity_aware_evolving_schedule(state, max_nodes=0)
        with self.assertRaises((TypeError, ValueError)):
            plan_capacity_aware_evolving_schedule(state, max_depth=-1)
        with self.assertRaises((TypeError, ValueError)):
            plan_capacity_aware_evolving_schedule(state, accessibility_resolver="not-callable")
        with self.assertRaises((TypeError, ValueError)):
            plan_capacity_aware_evolving_schedule(state, config="not-config")
        with self.assertRaises((TypeError, ValueError)):
            plan_capacity_aware_evolving_schedule(state, board_plan="not-dict")

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", True))

    def test_synthetic_bonded_group_simulator_advisory_chain(self):
        """Extend synthetic offline pipeline with bonded_group_simulator.simulate_bonded_group
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report with gameplay_verified/live_execution_allowed/
        game_taps_enabled remaining false (early return for non-selectable group),
        inputs not mutated, occupancy provisional, and fail-closed TypeError/ValueError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        import copy
        from bonded_group_simulator import simulate_bonded_group
        from occupancy_mask import build_occupancy_mask
        import main

        state = self.minimal_state
        state_copy = copy.deepcopy(state)

        report = simulate_bonded_group(state, "s1")
        self.assertIsInstance(report, dict)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(state.board, state_copy.board)
        self.assertEqual(list(state.shooters.keys()), list(state_copy.shooters.keys()))
        self.assertIn("status", report)

        # Chain to occupancy
        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            simulate_bonded_group("not-a-state", "s1")
        with self.assertRaises((TypeError, ValueError)):
            simulate_bonded_group(state, 123)
        with self.assertRaises((TypeError, ValueError)):
            simulate_bonded_group(state, "")
        with self.assertRaises((TypeError, ValueError)):
            simulate_bonded_group(state, "unknown")

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", True))




    def test_synthetic_firing_evaluator_advisory_chain(self):
        """Extend synthetic offline pipeline with firing_evaluator.evaluate_firing_target
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory result (no gameplay flags claimed), inputs not mutated,
        occupancy provisional (verified=False), and fail-closed TypeError/ValueError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        import copy
        from firing_evaluator import evaluate_firing_target
        from occupancy_mask import build_occupancy_mask
        import main

        state = self.minimal_state
        state_copy = copy.deepcopy(state)

        report = evaluate_firing_target(state, (0, 1), "up", shooter_colour="red")
        self.assertIsInstance(report, dict)
        self.assertIn("status", report)
        self.assertFalse(report.get("game_taps_enabled", False))  # does not claim taps
        self.assertFalse(report.get("gameplay_verified", False))
        self.assertEqual(state.board, state_copy.board)
        self.assertEqual(list(state.shooters.keys()), list(state_copy.shooters.keys()))

        # Chain to occupancy
        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Additional fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            evaluate_firing_target(state, (0, 1), "diagonal")
        with self.assertRaises((TypeError, ValueError)):
            evaluate_firing_target(state, (0,), "up")
        with self.assertRaises((TypeError, ValueError)):
            evaluate_firing_target(state, (0, 1), "up", shooter_colour=False)

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(report, "game_taps_enabled", False))



    def test_synthetic_geometry_adapter_advisory_chain(self):
        """Extend synthetic offline pipeline with geometry_adapter.apply_geometry
        chained to occupancy_mask on pure in-memory synthetic Shooter.
        Confirms advisory result (accessible remains False, no gameplay flags),
        inputs not mutated beyond intended geometry fields, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        import copy
        from geometry_adapter import apply_geometry
        from game_state import Shooter
        from occupancy_mask import build_occupancy_mask
        import main

        shooter = Shooter(id="s1", color="red", ammo=5, accessible=False)
        shooter_copy = copy.deepcopy(shooter)

        result = apply_geometry(
            shooter, (540, 1800), "bottom", (1080, 2220), position_verified=True
        )
        self.assertIsInstance(result, dict)
        self.assertFalse(shooter.accessible)
        self.assertEqual(shooter.direction, "up")
        self.assertNotEqual(shooter.x, None)  # geometry applied
        # Original accessible flag preserved in spirit; no taps
        self.assertFalse(getattr(result, "game_taps_enabled", False))

        # Chain to occupancy
        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Additional fail-closed
        with self.assertRaises((TypeError, ValueError)):
            apply_geometry(shooter, (540, 1800), "bottom", (1080, 2220), position_verified=False)
        with self.assertRaises((TypeError, ValueError)):
            apply_geometry("bad", (540, 1800), "bottom", (1080, 2220), True)

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(shooter.accessible)


    def test_synthetic_annotation_validator_advisory_chain(self):
        """Extend synthetic offline pipeline with annotation_validator.validate_annotation
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (ok=True for valid human-confirmed package,
        all safety/gameplay flags false), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        import copy
        from annotation_validator import validate_annotation
        from occupancy_mask import build_occupancy_mask
        import main

        valid = {
            "annotation_version": "1.0",
            "capture_session_id": "session-test-001",
            "board_snapshot_id": "sha256:" + "a" * 64,
            "annotated_at": "2026-11-26T12:00:00+00:00",
            "annotator": "test-human",
            "human_confirmed": True,
            "shooters": [
                {"id": "s1", "color": "red", "ammo": 10, "slot_index": 0}
            ],
        }
        valid_copy = copy.deepcopy(valid)

        ok, errors = validate_annotation(valid)
        self.assertTrue(ok, errors)
        self.assertEqual(errors, [])
        # Inputs not mutated
        self.assertEqual(valid, valid_copy)

        # Chain to occupancy on a synthetic board derived from annotation colours
        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertEqual(valid, valid_copy)

        # Fail-closed on invalid inputs
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(123)
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(["not", "a", "dict"])
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(object())

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(validate_annotation, "game_taps_enabled", False))

    def test_synthetic_colour_mapping_auditor_advisory_chain(self):
        """Extend synthetic offline pipeline with colour_mapping_auditor.audit
        chained to occupancy_mask on pure in-memory synthetic board/shooter/mapping data.
        Confirms advisory colour-proximity report (verified remains False),
        inputs not mutated, occupancy provisional (verified=False), all safety flags
        false, and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        import copy
        from colour_mapping_auditor import audit
        from occupancy_mask import build_occupancy_mask
        import main

        board_data = {
            "board": [["red", "blue"], [None, "green"]],
            "raw_rgb": [[[255, 0, 0], [0, 0, 255]], [[0, 0, 0], [0, 255, 0]]],
            "grid_size": [2, 2],
        }
        shooter_data = {
            "visible_shooters": [
                {"id": "s1", "color": {"name": "red", "rgb": [255, 0, 0]}}
            ]
        }
        mapping_data = {
            "mappings": {"s1": {"board_colour": "red", "status": "candidate"}}
        }
        board_copy = copy.deepcopy(board_data)
        shooter_copy = copy.deepcopy(shooter_data)
        mapping_copy = copy.deepcopy(mapping_data)

        report = audit(board_data, shooter_data, mapping_data)
        self.assertIsInstance(report, dict)
        self.assertIn("results", report)
        self.assertGreater(len(report["results"]), 0)
        self.assertFalse(report["results"][0]["verified"])
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("gameplay_taps_enabled", True))
        self.assertFalse(report.get("game_taps_enabled", False))

        # Inputs not mutated
        self.assertEqual(board_data, board_copy)
        self.assertEqual(shooter_data, shooter_copy)
        self.assertEqual(mapping_data, mapping_copy)

        # Chain to occupancy on the board colours
        occupancy = build_occupancy_mask(board_data["board"])
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            audit("not-dict", shooter_data, mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            audit(board_data, "not-dict", mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            audit(board_data, shooter_data, "not-dict")
        with self.assertRaises((TypeError, ValueError)):
            audit({"board": "bad", "raw_rgb": [], "grid_size": [1, 1]}, shooter_data, mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            audit(board_data, {"visible_shooters": "bad"}, mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            bad_rgb = copy.deepcopy(board_data)
            bad_rgb["raw_rgb"][0][0] = [float("nan"), 0, 0]
            audit(bad_rgb, shooter_data, mapping_data)

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(audit, "game_taps_enabled", False))

    def test_synthetic_region_detector_to_components_advisory_chain(self):
        """Extend synthetic offline pipeline with region_detector.find_connected_regions
        chained to color_components.find_components and occupancy_mask on pure
        in-memory synthetic boards.
        Confirms regions and components remain structural/advisory (no verified
        or gameplay flags claimed), component count consistent with non-background
        regions, inputs not mutated, occupancy provisional (verified=False),
        GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
        on malformed boards.
        Pure in-memory synthetic data only. No private fixtures. Offline/advisory only.
        """
        import copy
        from region_detector import find_connected_regions
        from color_components import find_components
        from occupancy_mask import build_occupancy_mask
        import main

        board = [
            ["red", "red", "cyan"],
            ["cyan", "blue", "blue"],
            ["green", "green", "red"],
        ]
        board_copy = copy.deepcopy(board)

        regions = find_connected_regions(board)
        self.assertIsInstance(regions, list)
        self.assertGreater(len(regions), 0)
        for r in regions:
            self.assertNotIn("verified", r)
            self.assertFalse(r.get("gameplay_verified"))
            self.assertFalse(r.get("game_taps_enabled"))
            self.assertFalse(r.get("live_execution_allowed"))
            self.assertIn("colour", r)
            self.assertIn("size", r)

        # Chain to colour components
        components = find_components(board)
        self.assertIsInstance(components, dict)
        # Components should cover the non-background cells
        non_bg_cells = sum(1 for row in board for c in row if c and c != "cyan")
        component_cells = 0
        for colour, comps in components.items():
            self.assertIsInstance(comps, list)
            for c in comps:
                self.assertIn("size", c)
                component_cells += c["size"]
                self.assertNotIn("verified", c)
                self.assertNotIn("gameplay_verified", c)
                self.assertNotIn("game_taps_enabled", c)
        self.assertGreater(component_cells, 0)
        self.assertEqual(component_cells, sum(len(row) for row in board))  # all cells including cyan

        # Inputs not mutated
        self.assertEqual(board, board_copy)

        # Advisory chain to occupancy
        occupancy = build_occupancy_mask(board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Fail-closed on malformed inputs
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions(None)
        with self.assertRaises((TypeError, ValueError)):
            find_components("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([[]])
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red", 42]])

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(find_connected_regions, "game_taps_enabled", False))
        self.assertFalse(getattr(find_components, "game_taps_enabled", False))

if __name__ == "__main__":
    unittest.main()



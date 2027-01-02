#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → observation_region_audit.audit_observation → colour_mapping_auditor.audit
→ conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry → conveyor_simulator.create_simulator
→ pure select_group/tick simulation steps + firing_simulator.simulate on synthetic board → conveyor_simulator.record_shots + sequential_firing_simulator.simulate_sequence → shooter_order_planner.plan_orders
→ ammo_reconciliation.reconcile_simulated_ammo + validate_ammo_observation
→ evidence_coordinator.audit_transition.

Extends the longest pure in-memory advisory chain with pure evidence-coordinator
board-transition audit after ammunition reconciliation. Confirms structural results
only (transition_verified and tile_removals_verified remain False; game_taps_enabled
False; inputs unchanged), no mutation of boards, fail-closed on malformed inputs,
and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from observation_region_audit import audit_observation
from colour_mapping_auditor import audit
from conveyor_timeline import build_timeline_report
from conveyor_geometry import calculate_firing_geometry
from conveyor_simulator import create_simulator
from firing_simulator import simulate as firing_simulate
from sequential_firing_simulator import simulate_sequence
from shooter_order_planner import plan_orders
from ammo_reconciliation import reconcile_simulated_ammo, validate_ammo_observation
from evidence_coordinator import audit_transition
import main


def _make_synthetic_observation():
    board = [["red", "cyan"], ["red", "cyan"]]
    rgb = [[[255, 0, 0], [0, 255, 255]], [[255, 0, 0], [0, 255, 255]]]
    counts = {"red": 2, "cyan": 2}
    digest = "a" * 64
    return {
        "snapshot_id": "sha256:" + digest,
        "board_snapshot_id": "sha256:" + digest,
        "source_sha256": digest,
        "grid_size": [2, 2],
        "image_size": [200, 200],
        "bounds": [10, 10, 190, 190],
        "board": board,
        "raw_rgb": rgb,
        "counts": counts,
        "gameplay_verified": False,
        "vision_classification_verified": False,
        "game_taps_enabled": False,
    }


def _make_colour_mapping_inputs():
    """Minimal valid synthetic board, shooters and mappings for colour audit."""
    board_data = {
        "grid_size": [2, 2],
        "board": [
            ["red", "cyan"],
            ["red", "cyan"],
        ],
        "raw_rgb": [
            [[200, 20, 20], [20, 200, 200]],
            [[200, 20, 20], [20, 200, 200]],
        ],
    }
    shooter_data = {
        "visible_shooters": [
            {"id": "synth-s1", "color": {"name": "red", "rgb": [195, 25, 25]}},
            {"id": "synth-s2", "color": {"name": "cyan", "rgb": [25, 195, 195]}},
        ]
    }
    mapping_data = {
        "mappings": {
            "synth-s1": {"board_colour": "red", "status": "visual_candidate"},
            "synth-s2": {"board_colour": "cyan", "status": "visual_candidate"},
        }
    }
    return board_data, shooter_data, mapping_data


def _make_timeline_observations():
    return {
        "bottom_1": {"ammo": 2, "colour": "white"},
        "right_2": {"ammo": 2, "colour": "white"},
        "top_2": {"ammo": 1, "colour": "white"},
        "left_1": {"ammo": 1, "colour": "white"},
        "bottom_2": {"ammo": 3, "colour": "blue"},
        "right_1": {"ammo": 2, "colour": "blue"},
        "top_1": {"ammo": 1, "colour": "blue"},
        "left_2": {"ammo": 0, "colour": "blue"},
    }


class TestLongestAdvisoryChainObservationRegionColourMappingTimelineGeometrySimulatorFiringSequentialRecordOrderAmmoEvidence(
    unittest.TestCase
):
    def test_observation_region_colour_mapping_timeline_geometry_simulator_firing_order_ammo_evidence_extension(self):
        # Prior: pure observation region audit on synthetic data
        obs = _make_synthetic_observation()
        original_obs = copy.deepcopy(obs)
        region_result = audit_observation(obs)
        self.assertIsInstance(region_result, dict)
        self.assertIn("region_count", region_result)
        self.assertIn("colour_counts", region_result)
        self.assertFalse(region_result.get("colour_truth_verified", True))
        self.assertFalse(region_result.get("gameplay_verified", True))
        self.assertFalse(region_result.get("game_taps_enabled", True))
        self.assertEqual(obs, original_obs)

        board_data, shooter_data, mapping_data = _make_colour_mapping_inputs()
        original_board = copy.deepcopy(board_data)
        original_shooters = copy.deepcopy(shooter_data)
        original_mappings = copy.deepcopy(mapping_data)
        report = audit(board_data, shooter_data, mapping_data)
        self.assertIsInstance(report, dict)
        self.assertIn("method", report)
        self.assertIn("results", report)
        self.assertIn("board_colour_profiles", report)
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("gameplay_taps_enabled", True))
        self.assertTrue(all(not item.get("verified", True) for item in report["results"]))
        self.assertEqual(board_data, original_board)
        self.assertEqual(shooter_data, original_shooters)
        self.assertEqual(mapping_data, original_mappings)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        observations = _make_timeline_observations()
        original_observations = copy.deepcopy(observations)
        timeline_report = build_timeline_report(observations)
        self.assertIsInstance(timeline_report, dict)
        self.assertIn("sequence", timeline_report)
        self.assertEqual(timeline_report.get("sequence"), ["bottom", "right", "top", "left"])
        self.assertIn("snapshots", timeline_report)
        self.assertEqual(len(timeline_report["snapshots"]), 4)
        self.assertIn("candidate_tracks", timeline_report)
        self.assertFalse(timeline_report.get("identity_verified", True))
        self.assertFalse(timeline_report.get("gameplay_taps_enabled", True))
        self.assertEqual(observations, original_observations)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        screen_center = (540, 1110)
        image_size = (1080, 2220)
        board_bounds = (40, 400, 1040, 1400)
        grid_size = (10, 10)
        segment = "bottom"
        original_center = copy.deepcopy(screen_center)
        original_size = copy.deepcopy(image_size)
        original_bounds = copy.deepcopy(board_bounds)
        original_grid = copy.deepcopy(grid_size)
        geometry = calculate_firing_geometry(
            screen_center, segment, image_size,
            board_bounds=board_bounds, grid_size=grid_size,
        )
        self.assertIsInstance(geometry, dict)
        self.assertIn("direction", geometry)
        self.assertIn("first_board_cell", geometry)
        self.assertIn("segment", geometry)
        self.assertEqual(geometry["segment"], segment)
        self.assertIn(geometry["direction"], ("up", "down", "left", "right"))
        self.assertFalse(geometry.get("verified_screen_position", True))
        self.assertFalse(geometry.get("game_taps_enabled", True))
        self.assertNotIn("actual_firing_verified", geometry)
        self.assertNotIn("gameplay_access_enabled", geometry)
        self.assertEqual(screen_center, original_center)
        self.assertEqual(image_size, original_size)
        self.assertEqual(board_bounds, original_bounds)
        self.assertEqual(grid_size, original_grid)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        shooter_records = [
            {"id": "s1", "group_id": "g1", "ammo": 2},
            {"id": "s2", "group_id": "g1", "ammo": 2},
        ]
        original_records = copy.deepcopy(shooter_records)
        sim = create_simulator(shooter_records)
        report = sim.report()
        self.assertIsInstance(report, dict)
        self.assertTrue(report.get("simulation_only", False))
        self.assertFalse(report.get("live_taps_enabled", True))
        self.assertFalse(report.get("live_actions_performed", True))
        self.assertEqual(shooter_records, original_records)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        selected = sim.select_group("g1")
        self.assertTrue(selected)
        ticked = sim.tick()
        self.assertTrue(ticked)
        after_report = sim.report()
        self.assertIsInstance(after_report, dict)
        self.assertTrue(after_report.get("simulation_only", False))
        self.assertFalse(after_report.get("live_taps_enabled", True))
        self.assertFalse(after_report.get("live_actions_performed", True))
        self.assertGreater(after_report.get("tick_count", 0), 0)
        self.assertEqual(len(after_report.get("active_shooters", [])), 2)
        self.assertEqual(shooter_records, original_records)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        direction_map = {
            "up": "bottom_up",
            "down": "top_down",
            "left": "right_left",
            "right": "left_right",
        }
        firing_direction = direction_map[geometry["direction"]]
        synthetic_board = [["cyan"] * 35 for _ in range(35)]
        original_synth_board = copy.deepcopy(synthetic_board)
        firing_result = firing_simulate(synthetic_board, firing_direction, 0, "cyan", 5)
        self.assertIsInstance(firing_result, dict)
        self.assertIn("status", firing_result)
        self.assertIn("removed_count", firing_result)
        self.assertEqual(firing_result["removed_count"], 5)
        self.assertEqual(synthetic_board, original_synth_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        recorded = sim.record_shots("s1", 1)
        self.assertTrue(recorded)
        after_shots_report = sim.report()
        self.assertIsInstance(after_shots_report, dict)
        self.assertTrue(after_shots_report.get("simulation_only", False))
        self.assertFalse(after_shots_report.get("live_taps_enabled", True))
        self.assertFalse(after_shots_report.get("live_actions_performed", True))
        active = {s["id"]: s for s in after_shots_report.get("active_shooters", [])}
        self.assertEqual(active.get("s1", {}).get("ammo"), 1)
        self.assertEqual(active.get("s2", {}).get("ammo"), 2)
        self.assertEqual(shooter_records, original_records)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        seq_board = [["cyan"] * 10 for _ in range(10)]
        original_seq_board = copy.deepcopy(seq_board)
        seq_shooters = [
            {"id": "seq-1", "direction": firing_direction, "lane": 0, "colour": "cyan", "ammo": 3},
            {"id": "seq-2", "direction": firing_direction, "lane": 1, "colour": "cyan", "ammo": 2},
        ]
        original_seq_shooters = copy.deepcopy(seq_shooters)
        seq_result = simulate_sequence(seq_board, seq_shooters)
        self.assertIsInstance(seq_result, dict)
        self.assertEqual(seq_result.get("shooters_simulated"), 2)
        self.assertGreater(seq_result.get("total_shots_used", 0), 0)
        self.assertGreater(seq_result.get("total_pixels_removed", 0), 0)
        self.assertTrue(seq_result.get("original_board_unchanged", False))
        self.assertFalse(seq_result.get("gameplay_actions_performed", True))
        self.assertEqual(seq_board, original_seq_board)
        self.assertEqual(seq_shooters, original_seq_shooters)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        order_board = [["cyan", "white"], ["cyan", "white"]]
        original_order_board = copy.deepcopy(order_board)
        order_shooters = [
            {"id": "ord-1", "direction": firing_direction, "lane": 0, "colour": "cyan", "ammo": 2},
            {"id": "ord-2", "direction": firing_direction, "lane": 1, "colour": "white", "ammo": 2},
        ]
        original_order_shooters = copy.deepcopy(order_shooters)
        plan = plan_orders(order_board, order_shooters)
        self.assertIsInstance(plan, dict)
        self.assertIn("orders_evaluated", plan)
        self.assertGreaterEqual(plan.get("orders_evaluated", 0), 1)
        self.assertIn("best_shooter_order", plan)
        self.assertIn("best_result", plan)
        self.assertFalse(plan.get("gameplay_actions_performed", True))
        self.assertEqual(order_board, original_order_board)
        self.assertEqual(order_shooters, original_order_shooters)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # New extension: pure ammunition conservation reconciliation after sequential/plan steps
        recon = reconcile_simulated_ammo(3, 1, 2)
        self.assertIsInstance(recon, dict)
        self.assertTrue(recon.get("consistent", False))
        self.assertEqual(recon.get("status"), "RECONCILED")
        self.assertEqual(recon.get("expected_remaining"), 2)

        mismatch = reconcile_simulated_ammo(3, 1, 0)
        self.assertIsInstance(mismatch, dict)
        self.assertFalse(mismatch.get("consistent", True))
        self.assertEqual(mismatch.get("status"), "AMMUNITION_DELTA_MISMATCH")
        self.assertEqual(mismatch.get("expected_remaining"), 2)

        incomplete_obs = {
            "position_id": "bottom_1",
            "capture_session_id": "synth-session",
            "board_snapshot_id": "sha256:" + ("b" * 64),
            "observed_at": "2026-12-27T00:00:00Z",
        }
        original_incomplete = copy.deepcopy(incomplete_obs)
        ammo_val = validate_ammo_observation("bottom_1", 2, incomplete_obs)
        self.assertIsInstance(ammo_val, dict)
        self.assertFalse(ammo_val.get("verified", True))
        self.assertIn("checks", ammo_val)
        self.assertFalse(ammo_val["checks"].get("explicit_user_confirmation", True))
        self.assertEqual(ammo_val.get("ammo"), 2)
        self.assertEqual(incomplete_obs, original_incomplete)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # New extension: pure evidence-coordinator board-transition audit after ammo steps
        prev_board = [["red"] * 5 for _ in range(5)]
        curr_board = [["red"] * 5 for _ in range(5)]
        curr_board[2][2] = "cyan"
        original_prev = copy.deepcopy(prev_board)
        original_curr = copy.deepcopy(curr_board)
        trans = audit_transition(prev_board, curr_board)
        self.assertIsInstance(trans, dict)
        self.assertIn("status", trans)
        self.assertIn("changed_cells", trans)
        self.assertFalse(trans.get("transition_verified", True))
        self.assertFalse(trans.get("tile_removals_verified", True))
        self.assertFalse(trans.get("game_taps_enabled", True))
        self.assertEqual(prev_board, original_prev)
        self.assertEqual(curr_board, original_curr)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_geometry_fail_closed_on_malformed(self):
        valid_center = (540, 1110)
        valid_size = (1080, 2220)
        original_center = copy.deepcopy(valid_center)
        original_size = copy.deepcopy(valid_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry(valid_center, 123, valid_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry("not-a-pair", "bottom", valid_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry(valid_center, "bottom", (1080,))
        with self.assertRaises(TypeError):
            calculate_firing_geometry(valid_center, "bottom", valid_size, board_bounds=(1, 2, 3))
        with self.assertRaises(TypeError):
            calculate_firing_geometry((540, True), "bottom", valid_size)
        with self.assertRaises(ValueError):
            calculate_firing_geometry(valid_center, "diagonal", valid_size)
        self.assertEqual(valid_center, original_center)
        self.assertEqual(valid_size, original_size)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_simulator_fail_closed_on_malformed(self):
        valid_records = [{"id": "s1", "ammo": 1}]
        original = copy.deepcopy(valid_records)
        with self.assertRaises(TypeError):
            create_simulator(None)
        with self.assertRaises(TypeError):
            create_simulator("not-a-list")
        with self.assertRaises(TypeError):
            create_simulator([{"id": 123, "ammo": 1}])
        self.assertEqual(valid_records, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_timeline_fail_closed_still_holds(self):
        observations = _make_timeline_observations()
        original_obs = copy.deepcopy(observations)
        with self.assertRaises(TypeError):
            build_timeline_report(None)
        with self.assertRaises(TypeError):
            build_timeline_report("not-a-dict")
        with self.assertRaises(ValueError):
            incomplete = {k: v for k, v in observations.items() if k != "bottom_1"}
            build_timeline_report(incomplete)
        self.assertEqual(observations, original_obs)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_firing_simulate_fail_closed(self):
        board = [["cyan"] * 35 for _ in range(35)]
        original = copy.deepcopy(board)
        with self.assertRaises(TypeError):
            firing_simulate(None, "top_down", 0, "cyan", 1)
        with self.assertRaises(ValueError):
            firing_simulate(board, "unknown", 0, "cyan", 1)
        self.assertEqual(board, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_plan_orders_fail_closed(self):
        board = [["cyan"]]
        original = copy.deepcopy(board)
        with self.assertRaises(TypeError):
            plan_orders(None, [])
        with self.assertRaises(TypeError):
            plan_orders(board, "not-a-list")
        with self.assertRaises(ValueError):
            plan_orders(board, [])
        self.assertEqual(board, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_ammo_reconciliation_invalid_counts(self):
        bad = reconcile_simulated_ammo(-1, 1, 0)
        self.assertIsInstance(bad, dict)
        self.assertFalse(bad.get("consistent", True))
        self.assertEqual(bad.get("status"), "INVALID_AMMUNITION_COUNTS")
        self.assertIsNone(bad.get("expected_remaining"))

        bad2 = reconcile_simulated_ammo(3, "one", 2)
        self.assertFalse(bad2.get("consistent", True))
        self.assertEqual(bad2.get("status"), "INVALID_AMMUNITION_COUNTS")

        with self.assertRaises(TypeError):
            validate_ammo_observation(123, 2, {})
        with self.assertRaises(TypeError):
            validate_ammo_observation("bottom_1", 2, "not-a-dict")
        self.assertFalse(main.GAME_TAPS_ENABLED)



    def test_evidence_audit_transition_fail_closed(self):
        valid_prev = [["red"] * 5 for _ in range(5)]
        valid_curr = [["red"] * 5 for _ in range(5)]
        original_prev = copy.deepcopy(valid_prev)
        original_curr = copy.deepcopy(valid_curr)
        with self.assertRaises(TypeError):
            audit_transition(None, valid_curr)
        with self.assertRaises(TypeError):
            audit_transition(valid_prev, "not-a-list")
        with self.assertRaises(ValueError):
            audit_transition([["red", "red"], ["cyan", "cyan"]], [["red", "blue"], ["cyan", "cyan"]])  # too small for edge width
        self.assertEqual(valid_prev, original_prev)
        self.assertEqual(valid_curr, original_curr)
        self.assertFalse(main.GAME_TAPS_ENABLED)

if __name__ == "__main__":
    unittest.main()

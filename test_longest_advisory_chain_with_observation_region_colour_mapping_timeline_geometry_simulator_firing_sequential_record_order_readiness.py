#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → observation_region_audit.audit_observation → colour_mapping_auditor.audit
→ conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry → conveyor_simulator.create_simulator
→ pure select_group/tick simulation steps + firing_simulator.simulate on synthetic board → conveyor_simulator.record_shots + sequential_firing_simulator.simulate_sequence → shooter_order_planner.plan_orders → readiness_coordinator.assess.

Extends the longest pure in-memory advisory chain with pure readiness assessment on synthetic GameState and audit dicts after shooter-order planning.
Confirms structural results only (simulation_only/live_taps_enabled remain False; inputs unchanged),
no mutation of inputs, fail-closed on malformed inputs (TypeError),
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
from readiness_coordinator import assess
from game_state import GameState, Shooter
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


class TestLongestAdvisoryChainObservationRegionColourMappingTimelineGeometrySimulatorFiringSequentialRecordOrderReadiness(
    unittest.TestCase
):
    def test_observation_region_colour_mapping_timeline_geometry_simulator_firing_extension(self):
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

        # Prior: pure colour-mapping proximity audit on independent data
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

        # Prior: pure conveyor timeline construction on independent synthetic observations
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

        # Prior: pure firing-geometry calculation on synthetic screen inputs
        screen_center = (540, 1110)
        segment = "bottom"
        image_size = (1080, 2220)
        board_bounds = (201, 431, 881, 1113)
        grid_size = (35, 35)
        original_center = copy.deepcopy(screen_center)
        original_size = copy.deepcopy(image_size)
        original_bounds = copy.deepcopy(board_bounds)
        original_grid = copy.deepcopy(grid_size)

        geometry = calculate_firing_geometry(
            screen_center=screen_center,
            segment=segment,
            image_size=image_size,
            board_bounds=board_bounds,
            grid_size=grid_size,
            position_verified=False,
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

        # Inputs unchanged
        self.assertEqual(screen_center, original_center)
        self.assertEqual(image_size, original_size)
        self.assertEqual(board_bounds, original_bounds)
        self.assertEqual(grid_size, original_grid)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Prior: pure conveyor simulator construction on synthetic shooter records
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

        # New extension: pure select_group + tick simulation steps
        selected = sim.select_group("g1")
        self.assertTrue(selected)
        ticked = sim.tick(1)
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

        # New extension: pure firing simulation on synthetic board using geometry direction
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
        self.assertEqual(synthetic_board, original_synth_board)  # original unchanged
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # New extension: pure record_shots on the already-selected conveyor simulator
        recorded = sim.record_shots("s1", 1)
        self.assertTrue(recorded)
        after_shots_report = sim.report()
        self.assertIsInstance(after_shots_report, dict)
        self.assertTrue(after_shots_report.get("simulation_only", False))
        self.assertFalse(after_shots_report.get("live_taps_enabled", True))
        self.assertFalse(after_shots_report.get("live_actions_performed", True))
        # Ammo of s1 reduced by 1; s2 unchanged
        active = {s["id"]: s for s in after_shots_report.get("active_shooters", [])}
        self.assertEqual(active.get("s1", {}).get("ammo"), 1)
        self.assertEqual(active.get("s2", {}).get("ammo"), 2)
        self.assertEqual(shooter_records, original_records)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # New extension: pure sequential multi-shooter simulation using the geometry direction
        seq_board = [["cyan"] * 10 for _ in range(10)]
        original_seq_board = copy.deepcopy(seq_board)
        seq_shooters = [
            {"id": "seq-1", "direction": firing_direction, "lane": 0, "colour": "cyan", "ammo": 3},
            {"id": "seq-2", "direction": firing_direction, "lane": 1, "colour": "cyan", "ammo": 2},
        ]
        seq_result = simulate_sequence(seq_board, seq_shooters)
        self.assertIsInstance(seq_result, dict)
        self.assertEqual(seq_result.get("shooters_simulated"), 2)
        self.assertGreater(seq_result.get("total_shots_used", 0), 0)
        self.assertGreater(seq_result.get("total_pixels_removed", 0), 0)
        self.assertTrue(seq_result.get("original_board_unchanged", False))
        self.assertFalse(seq_result.get("gameplay_actions_performed", True))
        self.assertEqual(seq_board, original_seq_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # New extension: pure shooter-order planning on synthetic board using geometry-derived direction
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

        # New extension: pure readiness assessment on synthetic GameState and audit dicts
        synth_board = [["cyan", None], [None, "white"]]
        shooter = Shooter(id="r1", color="cyan", ammo=2, direction="up", accessible=True)
        state = GameState(board=synth_board, shooters={"r1": shooter})
        state.colour_mappings_verified = False
        original_state_board = copy.deepcopy(state.board)
        audit_dict = {"initial_occupancy_user_confirmed": False, "colour_classification_verified": False}
        calibration = {"shooters": []}
        identity = {"identity_verified": False}
        firing = {"actual_firing_verified": False}
        readiness = assess(state, audit_dict, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertIn("checks", readiness)
        self.assertIn("diagnostic_ready", readiness)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertEqual(state.board, original_state_board)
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
            plan_orders(board, [])  # empty shooters
        self.assertEqual(board, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_assess_fail_closed(self):
        board = [["cyan"]]
        shooter = Shooter(id="r1", color="cyan", ammo=1)
        state = GameState(board=board, shooters={"r1": shooter})
        state.colour_mappings_verified = False
        original = copy.deepcopy(state.board)
        with self.assertRaises(TypeError):
            assess(None, {}, {}, {}, {})
        with self.assertRaises(TypeError):
            assess(state, "not-dict", {}, {}, {})
        with self.assertRaises(TypeError):
            assess(state, {}, "not-dict", {}, {})
        with self.assertRaises(TypeError):
            assess(state, {}, {}, "not-dict", {})
        with self.assertRaises(TypeError):
            assess(state, {}, {}, {}, "not-dict")
        self.assertEqual(state.board, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

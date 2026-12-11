"""Synthetic offline end-to-end pipeline regressions.

Pure in-memory chain of advisory modules. No private fixtures, no filesystem
side effects beyond temporary files if needed, and all safety/verification
flags remain false. Never enables gameplay taps.
"""

import unittest
from copy import deepcopy

from game_state import GameState, Shooter
from accessibility_auditor import audit_accessibility
from color_matcher import build_color_match_report
from decision_planner import plan_next_decision


def make_synthetic_state():
    board = [
        ["red", "red", None],
        ["blue", None, "blue"],
        [None, "green", "green"],
    ]
    shooters = {
        "s1": Shooter(id="s1", color="red", ammo=3, direction="up"),
        "s2": Shooter(id="s2", color="blue", ammo=2, direction="down"),
    }
    return GameState(board=board, shooters=shooters)


class OfflineSyntheticPipelineTests(unittest.TestCase):
    def test_accessibility_and_color_match_keep_safety_flags_false(self):
        state = make_synthetic_state()
        state.colour_mappings_verified = False
        state.colour_mappings_verified = False
        original_board = deepcopy(state.board)

        accessibility = audit_accessibility(state)
        self.assertFalse(accessibility.get("game_taps_enabled", False))
        self.assertFalse(accessibility.get("gameplay_verified", False))
        self.assertEqual(state.board, original_board)

        board_data = {
            "board": state.board,
            "raw_rgb": [
                [[255, 0, 0], [255, 0, 0], [0, 0, 0]],
                [[0, 0, 255], [0, 0, 0], [0, 0, 255]],
                [[0, 0, 0], [0, 255, 0], [0, 255, 0]],
            ],
        }
        shooter_data = {
            "visible_shooters": [
                {"id": "s1", "color": {"name": "red", "rgb": [255, 0, 0]}, "ammo": 3},
                {"id": "s2", "color": {"name": "blue", "rgb": [0, 0, 255]}, "ammo": 2},
            ]
        }
        color_report = build_color_match_report(board_data, shooter_data)
        self.assertFalse(color_report.get("gameplay_colour_mapping_verified", False))
        self.assertFalse(color_report.get("game_taps_enabled", False))
        self.assertFalse(color_report.get("confirmed_targets", False))

    def test_decision_planner_on_synthetic_state_keeps_flags_false(self):
        """Chain decision_planner.plan_next_decision into the offline pipeline.
        Confirms advisory unified decision on pure in-memory GameState
        (gameplay_verified / game_taps_enabled / actions_performed remain false,
        ordinary_move_evidence_gated true, source state unchanged,
        inputs not mutated, and fail-closed TypeError on invalid state or reports).
        No private fixtures. Offline/advisory only.
        """
        state = make_synthetic_state()
        state.colour_mappings_verified = False
        state.colour_mappings_verified = False
        original_board = deepcopy(state.board)
        original_shooters = deepcopy(state.shooters)

        # Empty reports are accepted and remain advisory.
        decision = plan_next_decision(
            state,
            planning_report={},
            identity_audit={},
            candidate_report={},
            snapshot_report={},
        )
        self.assertIsInstance(decision, dict)
        self.assertFalse(decision.get("gameplay_verified", True))
        self.assertFalse(decision.get("game_taps_enabled", True))
        self.assertFalse(decision.get("actions_performed", True))
        self.assertTrue(decision.get("ordinary_move_evidence_gated"))
        self.assertIsNone(decision.get("powerup_advice"))
        # Inputs not mutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters, original_shooters)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            plan_next_decision("not a state")
        with self.assertRaises(TypeError):
            plan_next_decision(state, planning_report="not a dict")
        with self.assertRaises(TypeError):
            plan_next_decision(state, identity_audit=42)
        with self.assertRaises(TypeError):
            plan_next_decision(state, candidate_report=[])
        with self.assertRaises(TypeError):
            plan_next_decision(state, snapshot_report=True)

    def test_rejects_non_gamestate_before_any_work(self):
        with self.assertRaises(TypeError):
            audit_accessibility("not a state")
        with self.assertRaises(TypeError):
            plan_next_decision("not a state")

    def test_color_match_rejects_invalid_inputs_fail_closed(self):
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report("not a dict", {})
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report({}, "not a dict")

    def test_edge_change_and_ammo_reconciliation_on_synthetic_data(self):
        """Extend the offline chain with edge-change inspection and ammo reconciliation."""
        from edge_change_guard import inspect_edge_changes
        from ammo_reconciliation import reconcile_simulated_ammo, validate_ammo_observation

        state = make_synthetic_state()
        state.colour_mappings_verified = False
        state.colour_mappings_verified = False
        original_board = deepcopy(state.board)

        # Identical boards → UNCHANGED, flags false
        edge_report = inspect_edge_changes(state.board, state.board)
        self.assertEqual(edge_report["status"], "UNCHANGED")
        self.assertFalse(edge_report["board_transition_verified"])
        self.assertFalse(edge_report["game_taps_enabled"])
        self.assertEqual(state.board, original_board)

        # Ammo reconciliation on valid synthetic counts
        recon = reconcile_simulated_ammo(initial_ammo=5, shots_used=2, reported_remaining=3)
        self.assertTrue(recon["consistent"])
        self.assertEqual(recon["status"], "RECONCILED")
        self.assertEqual(recon["expected_remaining"], 3)

        # Observation validation remains advisory / fail-closed on incomplete provenance
        observations = {
            "position_id": "pos1",
            "ammo_verified_by_user": False,
        }
        obs_report = validate_ammo_observation("pos1", 3, observations)
        self.assertFalse(obs_report["verified"])
        self.assertIn("checks", obs_report)

        # Invalid counts rejected without claiming consistency
        bad = reconcile_simulated_ammo(initial_ammo=-1, shots_used=0, reported_remaining=0)
        self.assertFalse(bad["consistent"])
        self.assertEqual(bad["status"], "INVALID_AMMUNITION_COUNTS")


    def test_readiness_assess_on_synthetic_state_keeps_flags_false(self):
        """Chain readiness_coordinator.assess into the offline pipeline."""
        from readiness_coordinator import assess

        state = make_synthetic_state()
        state.colour_mappings_verified = False
        state.colour_mappings_verified = False
        original_board = deepcopy(state.board)

        # Empty evidence → diagnostic may be partial, but taps/autonomous always false
        result = assess(state, audit={}, calibration={}, identity={}, firing={})
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["autonomous_play_ready"])
        self.assertIsInstance(result["live_execution_blockers"], list)
        self.assertGreater(len(result["live_execution_blockers"]), 0)
        self.assertEqual(state.board, original_board)
        self.assertIn("checks", result)
        self.assertFalse(result["checks"]["live_execution_path_implemented"])

        # Fail-closed on non-GameState
        with self.assertRaises(TypeError):
            assess("not a state", {}, {}, {}, {})
        with self.assertRaises(TypeError):
            assess(state, "not a dict", {}, {}, {})



    def test_board_transition_auditor_on_synthetic_boards(self):
        """Chain board_transition_auditor.audit_transition into the offline pipeline."""
        from board_transition_auditor import audit_transition

        before = [
            ["red", "red", None],
            ["blue", None, "blue"],
            [None, "green", "green"],
        ]
        # Valid removal-only transition
        after_valid = [
            ["red", None, None],
            [None, None, "blue"],
            [None, "green", None],
        ]
        original_before = deepcopy(before)
        original_after = deepcopy(after_valid)

        result = audit_transition(before, after_valid)
        self.assertTrue(result["valid"])
        self.assertEqual(result["added"], 0)
        self.assertEqual(result["recoloured"], 0)
        self.assertGreater(result["removed"], 0)
        # Boards not mutated
        self.assertEqual(before, original_before)
        self.assertEqual(after_valid, original_after)

        # Invalid: added tile
        after_added = deepcopy(before)
        after_added[0][2] = "yellow"
        invalid = audit_transition(before, after_added)
        self.assertFalse(invalid["valid"])
        self.assertIn("New occupied tiles appeared", invalid["errors"])

        # Fail-closed
        with self.assertRaises(TypeError):
            audit_transition("not a list", before)
        with self.assertRaises(ValueError):
            audit_transition([], before)
        with self.assertRaises(TypeError):
            audit_transition([[True]], [[None]])

    def test_colour_mapping_auditor_on_synthetic_data_keeps_flags_false(self):
        """Chain colour_mapping_auditor.audit into the offline pipeline."""
        from colour_mapping_auditor import audit

        board_data = {
            "board": [
                ["red", "red", None],
                ["blue", None, "blue"],
                [None, "green", "green"],
            ],
            "raw_rgb": [
                [[255, 0, 0], [255, 0, 0], [0, 0, 0]],
                [[0, 0, 255], [0, 0, 0], [0, 0, 255]],
                [[0, 0, 0], [0, 255, 0], [0, 255, 0]],
            ],
            "grid_size": [3, 3],
        }
        shooter_data = {
            "visible_shooters": [
                {"id": "s1", "color": {"name": "red", "rgb": [255, 0, 0]}},
                {"id": "s2", "color": {"name": "blue", "rgb": [0, 0, 255]}},
            ]
        }
        mapping_data = {
            "mappings": {
                "s1": {"board_colour": "red", "status": "visual_candidate"},
                "s2": {"board_colour": "blue", "status": "visual_candidate"},
            }
        }
        original_board = deepcopy(board_data["board"])
        original_rgb = deepcopy(board_data["raw_rgb"])

        result = audit(board_data, shooter_data, mapping_data)
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("gameplay_taps_enabled", False))
        self.assertIsInstance(result.get("results"), list)
        self.assertGreater(len(result["results"]), 0)
        self.assertTrue(all(not item.get("verified", False) for item in result["results"]))
        # Inputs not mutated
        self.assertEqual(board_data["board"], original_board)
        self.assertEqual(board_data["raw_rgb"], original_rgb)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            audit("not a dict", shooter_data, mapping_data)
        with self.assertRaises(TypeError):
            audit(board_data, "not a dict", mapping_data)
        with self.assertRaises(TypeError):
            audit(board_data, shooter_data, "not a dict")
        with self.assertRaises((TypeError, ValueError)):
            bad_board = deepcopy(board_data)
            bad_board["board"] = "not a list"
            audit(bad_board, shooter_data, mapping_data)

    def test_color_topology_on_synthetic_board_keeps_flags_false(self):
        """Chain color_topology.analyze_board into the offline pipeline."""
        from color_topology import analyze_board

        # Fully filled board (analyze_board rejects None cells)
        board = [
            ["red", "red", "blue"],
            ["blue", "green", "green"],
            ["green", "red", "blue"],
        ]
        original = deepcopy(board)

        result = analyze_board(board)
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("pixel_removal_verified", False))
        self.assertTrue(result["checks"]["all_cells_accounted_for"])
        self.assertTrue(result["checks"]["colour_counts_reconstructed"])
        self.assertEqual(result["grid_size"], [3, 3])
        self.assertEqual(result["total_cells"], 9)
        self.assertGreater(len(result["components"]), 0)
        # Board not mutated
        self.assertEqual(board, original)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            analyze_board("not a list")
        with self.assertRaises(ValueError):
            analyze_board([])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["red", None], ["blue", "blue"]])  # None rejected
        with self.assertRaises(ValueError):
            analyze_board([["red", ""], ["blue", "blue"]])  # empty string rejected
        with self.assertRaises(TypeError):
            analyze_board([["red", 1], ["blue", "blue"]])  # non-string rejected



    def test_occupancy_mask_on_synthetic_board_keeps_verified_false(self):
        """Chain occupancy_mask.build_occupancy_mask into the offline pipeline."""
        from occupancy_mask import build_occupancy_mask

        # Board with mixed occupied / background / None
        board = [
            ["red", "cyan", None],
            ["blue", "green", "blue"],
            [None, "yellow", "green"],
        ]
        original = deepcopy(board)

        result = build_occupancy_mask(board)
        self.assertFalse(result.get("verified", True))
        self.assertEqual(result["height"], 3)
        self.assertEqual(result["width"], 3)
        self.assertEqual(result["foreground_total"], 4)  # red, blue, blue, yellow
        self.assertIn("red", result["foreground_counts"])
        self.assertEqual(result["foreground_counts"]["red"], 1)
        # Mask marks background and None as 0
        self.assertEqual(result["mask"][0], [1, 0, 0])
        self.assertEqual(result["mask"][1], [1, 0, 1])
        self.assertEqual(result["mask"][2], [0, 1, 0])
        # Input not mutated
        self.assertEqual(board, original)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            build_occupancy_mask("not a list")
        with self.assertRaises(ValueError):
            build_occupancy_mask([])
        with self.assertRaises(ValueError):
            build_occupancy_mask([[]])
        with self.assertRaises(TypeError):
            build_occupancy_mask([["red", 1]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([["red", ""]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([["red"], ["blue", "blue"]])  # non-rectangular



    def test_region_graph_on_synthetic_board_keeps_flags_false(self):
        """Chain region_graph.build_region_graph into the offline pipeline.
        Confirms structural report with gameplay flags false, checks pass,
        inputs not mutated, and fail-closed TypeError/ValueError on invalid
        boards. In-memory only; no private fixtures.
        """
        from region_graph import build_region_graph

        board = [
            ["red", "red", None],
            ["blue", None, "blue"],
            [None, "green", "green"],
        ]
        original = deepcopy(board)

        result = build_region_graph(board)
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertEqual(result["grid_size"], [3, 3])
        self.assertEqual(result["total_cells"], 9)
        self.assertGreater(result["region_count"], 0)
        self.assertTrue(result["checks"]["all_occupied_cells_assigned"])
        self.assertTrue(result["checks"]["region_sizes_sum_to_board"])
        # Board not mutated
        self.assertEqual(board, original)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            build_region_graph("not a list")
        with self.assertRaises(ValueError):
            build_region_graph([])
        with self.assertRaises(TypeError):
            build_region_graph([["red", 1]])
        with self.assertRaises(ValueError):
            build_region_graph([["red", ""]])
        with self.assertRaises(ValueError):
            build_region_graph([["red"], ["blue", "blue"]])  # non-rectangular

    def test_rgb_transition_audit_on_synthetic_observations_keeps_flags_false(self):
        """Chain rgb_transition_audit.audit_rgb into the offline pipeline.
        Confirms advisory visual transition report with visual_transition_verified,
        tile_removals_verified and game_taps_enabled remaining false, inputs not
        mutated, and fail-closed TypeError/ValueError on invalid RGB data.
        In-memory only; no private fixtures.
        """
        from rgb_transition_audit import audit_rgb
        from copy import deepcopy

        def make_obs(rgb_grid):
            return {
                "image_size": [1080, 2220],
                "grid_size": [3, 3],
                "bounds": [0, 0, 100, 100],
                "raw_rgb": rgb_grid,
            }

        rgb = [
            [[255, 0, 0], [255, 0, 0], [0, 0, 0]],
            [[0, 0, 255], [0, 0, 0], [0, 0, 255]],
            [[0, 0, 0], [0, 255, 0], [0, 255, 0]],
        ]
        original_rgb = deepcopy(rgb)
        prev = make_obs(rgb)
        # Identical → no significant change
        curr = make_obs(deepcopy(rgb))
        result = audit_rgb(prev, curr)
        self.assertEqual(result["status"], "NO_SIGNIFICANT_RGB_CHANGE")
        self.assertFalse(result["visual_transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertEqual(result["changed_cells"], 0)
        # Inputs not mutated
        self.assertEqual(prev["raw_rgb"], original_rgb)
        self.assertEqual(curr["raw_rgb"], original_rgb)

        # Interior change
        changed_rgb = deepcopy(rgb)
        changed_rgb[1][1] = [0, 255, 0]
        changed = make_obs(changed_rgb)
        result_change = audit_rgb(prev, changed)
        self.assertEqual(result_change["status"], "INTERIOR_RGB_CHANGES_DETECTED")
        self.assertGreater(result_change["interior_changes"], 0)
        self.assertFalse(result_change["visual_transition_verified"])
        self.assertFalse(result_change["game_taps_enabled"])

        # Fail-closed on invalid
        with self.assertRaises(TypeError):
            audit_rgb("not a dict", prev)
        with self.assertRaises(TypeError):
            audit_rgb(prev, None)
        with self.assertRaises(ValueError):
            bad = make_obs(deepcopy(rgb))
            bad["raw_rgb"][0][0] = [True, 0, 0]  # bool channel
            audit_rgb(prev, bad)
        with self.assertRaises(ValueError):
            bad = make_obs(deepcopy(rgb))
            bad["raw_rgb"][1][1] = [float("nan"), 0, 0]
            audit_rgb(prev, bad)
        with self.assertRaises(ValueError):
            mismatched = make_obs(deepcopy(rgb))
            mismatched["image_size"] = [720, 1280]
            audit_rgb(prev, mismatched)

    def test_persistent_transition_on_synthetic_observations_keeps_flags_false(self):
        """Chain persistent_transition into the offline pipeline.
        Confirms advisory persistent-change report with tile_removals_verified,
        board_transition_verified and game_taps_enabled remaining false,
        inputs not mutated, and fail-closed TypeError/ValueError on invalid
        observations. In-memory only; no private fixtures.
        """
        from persistent_transition import persistent_transition

        def make_obs(rgb_grid):
            return {
                "image_size": [1080, 2220],
                "grid_size": [3, 3],
                "bounds": [0, 0, 100, 100],
                "raw_rgb": rgb_grid,
            }

        rgb = [
            [[255, 0, 0], [255, 0, 0], [0, 0, 0]],
            [[0, 0, 255], [0, 0, 0], [0, 0, 255]],
            [[0, 0, 0], [0, 255, 0], [0, 255, 0]],
        ]
        original_rgb = deepcopy(rgb)
        baseline = make_obs(rgb)
        first = make_obs(deepcopy(rgb))
        second = make_obs(deepcopy(rgb))

        # Identical observations → no persistent change
        result = persistent_transition(baseline, first, second)
        self.assertEqual(result["status"], "NO_PERSISTENT_CHANGE")
        self.assertEqual(result["persistent_changes"], 0)
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["board_transition_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertTrue(result["persistent_changes_are_candidates_only"])
        # Inputs not mutated
        self.assertEqual(baseline["raw_rgb"], original_rgb)
        self.assertEqual(first["raw_rgb"], original_rgb)
        self.assertEqual(second["raw_rgb"], original_rgb)

        # Persistent interior change across both frames
        changed_rgb = deepcopy(rgb)
        changed_rgb[1][1] = [100, 100, 100]
        changed_first = make_obs(changed_rgb)
        changed_second = make_obs(deepcopy(changed_rgb))
        result_change = persistent_transition(baseline, changed_first, changed_second)
        self.assertEqual(result_change["status"], "PERSISTENT_INTERIOR_CANDIDATES")
        self.assertGreater(result_change["persistent_interior_changes"], 0)
        self.assertFalse(result_change["tile_removals_verified"])
        self.assertFalse(result_change["board_transition_verified"])
        self.assertFalse(result_change["game_taps_enabled"])

        # Fail-closed on invalid
        with self.assertRaises(TypeError):
            persistent_transition("not a dict", first, second)
        with self.assertRaises(TypeError):
            persistent_transition(baseline, None, second)
        with self.assertRaises(ValueError):
            bad = make_obs(deepcopy(rgb))
            bad["raw_rgb"][0][0] = [True, 0, 0]  # bool channel
            persistent_transition(baseline, bad, second)
        with self.assertRaises(ValueError):
            mismatched = make_obs(deepcopy(rgb))
            mismatched["image_size"] = [720, 1280]
            persistent_transition(baseline, mismatched, second)
        with self.assertRaises(ValueError):
            bad_grid = make_obs(deepcopy(rgb))
            bad_grid["grid_size"] = [True, 3]
            persistent_transition(baseline, bad_grid, second)

    def test_edge_confidence_on_synthetic_board_keeps_flags_false(self):
        """Chain edge_confidence.analyze_board into the offline pipeline.
        Confirms advisory edge-confidence report with tile_removals_verified,
        board_transition_verified and game_taps_enabled remaining false,
        all cells preserved, boundary/interior classification correct,
        inputs not mutated, and fail-closed TypeError/ValueError on invalid
        boards. In-memory only; no private fixtures.
        """
        from edge_confidence import analyze_board

        board = [
            ["red", "blue", "green"],
            ["blue", "red", "blue"],
            ["green", "blue", "red"],
        ]
        original_board = deepcopy(board)

        result = analyze_board(board)
        self.assertEqual(result["grid_size"], [3, 3])
        self.assertEqual(result["total_cells"], 9)
        self.assertEqual(result["boundary_cells"], 8)
        self.assertEqual(result["interior_cells"], 1)
        self.assertTrue(result["all_cells_preserved"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["board_transition_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertEqual(result["cells"][1][1]["confidence"], "provisional")
        self.assertFalse(result["cells"][1][1]["is_boundary"])
        self.assertEqual(result["cells"][0][0]["confidence"], "requires_confirmation")
        self.assertTrue(result["cells"][0][0]["is_boundary"])
        self.assertEqual(board, original_board)

        with self.assertRaises(TypeError):
            analyze_board("not a list")
        with self.assertRaises(ValueError):
            analyze_board([])
        with self.assertRaises(TypeError):
            analyze_board([["red", 1]])
        with self.assertRaises(ValueError):
            analyze_board([["red", ""]])
        with self.assertRaises(ValueError):
            analyze_board([["red"], ["blue", "blue"]])

    def test_identity_tracker_on_synthetic_observations_keeps_fail_closed(self):
        """Chain identity_tracker.validate_observations into the offline pipeline.
        Confirms advisory identity validation returns errors for unverified
        observations, accepts verified ones when references match, does not
        mutate inputs, and fail-closed TypeError on invalid data.
        No private fixtures; no gameplay flags set.
        """
        from identity_tracker import validate_observations

        shooters = {
            "s1": {"id": "s1", "color": "red"},
            "s2": {"id": "s2", "color": "blue"},
        }
        positions = {
            "pos1": {"id": "pos1", "lane": 1},
            "pos2": {"id": "pos2", "lane": 2},
        }
        original_shooters = deepcopy(shooters)
        original_positions = deepcopy(positions)

        # Valid verified observations → empty errors
        good_obs = [
            {
                "frame_id": "f1",
                "position_id": "pos1",
                "shooter_id": "s1",
                "verified": True,
            },
            {
                "frame_id": "f2",
                "position_id": "pos2",
                "shooter_id": "s2",
                "verified": True,
            },
        ]
        errors = validate_observations(good_obs, shooters, positions)
        self.assertEqual(errors, [])
        self.assertEqual(shooters, original_shooters)
        self.assertEqual(positions, original_positions)

        # Unverified → error
        unverified = [{
            "frame_id": "f1",
            "position_id": "pos1",
            "shooter_id": "s1",
            "verified": False,
        }]
        errors = validate_observations(unverified, shooters, positions)
        self.assertTrue(any("unverified identity" in e for e in errors))

        # Unknown position → error
        unknown_pos = [{
            "frame_id": "f1",
            "position_id": "unknown",
            "shooter_id": "s1",
            "verified": True,
        }]
        errors = validate_observations(unknown_pos, shooters, positions)
        self.assertTrue(any("unknown position" in e for e in errors))

        # Fail-closed
        with self.assertRaises(TypeError):
            validate_observations("not a list")
        with self.assertRaises(TypeError):
            validate_observations([], "not a dict", positions)
        with self.assertRaises(TypeError):
            validate_observations(["not a dict"], shooters, positions)

    def test_powerups_on_synthetic_inventory_keeps_actions_false(self):
        """Chain powerups inventory and effect description into the offline pipeline.
        Confirms advisory purchase plans and effect descriptions keep
        purchase_performed / game_action_performed false, inputs not mutated,
        and fail-closed TypeError/ValueError on invalid resource data.
        In-memory only; no private fixtures; no gameplay actions enabled.
        """
        from powerups import PowerUpInventory, describe_power_up_use, POWER_UPS

        inv = PowerUpInventory(
            gold=100,
            prices={"extra_tray": 50, "magic_glove": 75},
            charges={"extra_tray": 2},
            extra_tray_slots=1,
        )
        original_gold = inv.gold
        original_prices = dict(inv.prices)

        # Validation passes for clean state
        self.assertEqual(inv.validate(), [])

        # Purchase plan is advisory only
        plan = inv.purchase_plan("extra_tray")
        self.assertTrue(plan["eligible"])
        self.assertEqual(plan["reason"], "AFFORDABLE")
        self.assertFalse(plan.get("purchase_performed", True))
        self.assertEqual(inv.gold, original_gold)  # not mutated
        self.assertEqual(inv.prices, original_prices)

        # Insufficient gold remains advisory
        poor = PowerUpInventory(gold=10, prices={"extra_tray": 50})
        poor_plan = poor.purchase_plan("extra_tray")
        self.assertFalse(poor_plan["eligible"])
        self.assertEqual(poor_plan["reason"], "INSUFFICIENT_GOLD")
        self.assertFalse(poor_plan.get("purchase_performed", True))

        # Unknown power-up
        unknown = inv.purchase_plan("unknown_item")
        self.assertFalse(unknown["eligible"])
        self.assertEqual(unknown["reason"], "UNKNOWN_POWER_UP")

        # Effect description remains advisory
        effect = describe_power_up_use("angel_slime", selected_colour="red")
        self.assertTrue(effect["eligible"])
        self.assertFalse(effect.get("game_action_performed", True))
        self.assertEqual(effect["effect"], POWER_UPS["angel_slime"]["effect"])

        # Unobserved slot increment
        slots = describe_power_up_use("extra_tray", extra_slots=None)
        self.assertIsNone(slots["eligible"])
        self.assertEqual(slots["reason"], "SLOT_INCREMENT_UNOBSERVED")

        # Fail-closed on invalid
        with self.assertRaises(TypeError):
            describe_power_up_use(123)
        bad_inv = PowerUpInventory(gold="not an int")
        self.assertTrue(any("Gold" in e for e in bad_inv.validate()))
        none_gold = PowerUpInventory(gold=None)
        with self.assertRaises(ValueError):
            none_gold.record_level_gold_reward(10)
        with self.assertRaises(TypeError):
            none_gold.record_level_gold_reward("ten")
        with self.assertRaises(ValueError):
            PowerUpInventory(gold=5).record_level_gold_reward(-1)


    def test_firing_simulator_on_synthetic_board_keeps_input_unmutated(self):
        """Chain firing_simulator.simulate into the offline pipeline.
        Confirms pure simulation on a synthetic 35x35 board does not mutate
        the caller board, returns advisory results only (no gameplay flags),
        and fails closed on invalid inputs. No private fixtures. No taps.
        """
        from firing_simulator import simulate, validate_board

        # Minimal valid 35x35 board of one colour
        board = [["cyan"] * 35 for _ in range(35)]
        original = deepcopy(board)

        result = simulate(board, "top_down", 0, "cyan", 3)
        self.assertEqual(result["shots_used"], 3)
        self.assertEqual(result["removed_count"], 3)
        self.assertEqual(result["status"], "AMMO_EXHAUSTED")
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertEqual(board, original)  # caller board not mutated
        self.assertIsNotNone(result.get("simulated_board"))
        self.assertNotEqual(result["simulated_board"], board)  # copy was modified

        # Fail-closed
        with self.assertRaises(TypeError):
            simulate("not a board", "top_down", 0, "cyan", 1)
        with self.assertRaises(ValueError):
            simulate(board, "top_down", 0, "cyan", -1)
        with self.assertRaises(ValueError):
            validate_board([["a"] * 34])  # wrong size


    def test_conveyor_geometry_on_synthetic_centers_keeps_flags_false(self):
        """Chain conveyor_geometry.calculate_firing_geometry into the offline pipeline.
        Confirms advisory geometry report with game_taps_enabled remaining false,
        verified_screen_position reflecting the explicit flag only, inputs not
        mutated (pure function), and fail-closed TypeError/ValueError on invalid
        numeric pairs, unknown segments, and non-positive dimensions. No private
        fixtures. Offline/advisory only.
        """
        from conveyor_geometry import calculate_firing_geometry

        screen_center = (540, 2000)
        image_size = (1080, 2220)
        original_center = screen_center
        original_size = image_size

        result = calculate_firing_geometry(
            screen_center, "bottom", image_size, position_verified=True
        )
        self.assertEqual(result["segment"], "bottom")
        self.assertEqual(result["direction"], "up")
        self.assertIsInstance(result["first_board_cell"], tuple)
        self.assertEqual(len(result["first_board_cell"]), 2)
        self.assertTrue(result["verified_direction"])
        self.assertTrue(result["verified_screen_position"])
        self.assertFalse(result["game_taps_enabled"])
        # Inputs not mutated (pure)
        self.assertEqual(screen_center, original_center)
        self.assertEqual(image_size, original_size)

        # Unverified position stays false
        unverified = calculate_firing_geometry(
            screen_center, "right", image_size, position_verified=False
        )
        self.assertFalse(unverified["verified_screen_position"])
        self.assertFalse(unverified["game_taps_enabled"])
        self.assertEqual(unverified["direction"], "left")

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            calculate_firing_geometry("not a pair", "bottom", image_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry(screen_center, 123, image_size)
        with self.assertRaises(ValueError):
            calculate_firing_geometry(screen_center, "unknown", image_size)
        with self.assertRaises(ValueError):
            calculate_firing_geometry(screen_center, "bottom", (0, 2220))
        with self.assertRaises(TypeError):
            calculate_firing_geometry(screen_center, "bottom", image_size, board_bounds=(True, 0, 0, 0))
        with self.assertRaises(ValueError):
            calculate_firing_geometry(screen_center, "bottom", image_size, grid_size=(0, 35))

    def test_sequential_firing_simulator_on_synthetic_board_keeps_actions_false(self):
        """Chain sequential_firing_simulator.simulate_sequence into the offline pipeline.
        Confirms advisory sequential simulation on pure in-memory board and shooter
        dicts: original board not mutated, gameplay_actions_performed remains False,
        and fail-closed TypeError/ValueError on invalid board, non-list shooters,
        missing shooter fields, bad directions, or non-integer ammo. No private
        fixtures. Offline/advisory only.
        """
        from sequential_firing_simulator import simulate_sequence

        # Pure in-memory 3x3 board
        board = [
            ["red", "blue", None],
            ["red", None, "green"],
            [None, "blue", "green"],
        ]
        original_board = deepcopy(board)

        shooters = [
            {"direction": "top_down", "lane": 0, "colour": "red", "ammo": 2},
            {"direction": "left_right", "lane": 1, "colour": "green", "ammo": 1},
        ]
        original_shooters = deepcopy(shooters)

        result = simulate_sequence(board, shooters)

        self.assertEqual(result["shooters_simulated"], 2)
        self.assertGreaterEqual(result["total_shots_used"], 0)
        self.assertFalse(result["gameplay_actions_performed"])
        self.assertTrue(result["original_board_unchanged"])
        # Caller's inputs not mutated
        self.assertEqual(board, original_board)
        self.assertEqual(shooters, original_shooters)
        # Final board is a separate object
        self.assertIsNot(result["final_board"], board)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            simulate_sequence("not a board", shooters)
        with self.assertRaises(TypeError):
            simulate_sequence(board, "not a list")
        with self.assertRaises(ValueError):
            simulate_sequence([], shooters)
        with self.assertRaises(ValueError):
            simulate_sequence(board, [{"direction": "top_down", "lane": 0, "colour": "red"}])  # missing ammo
        with self.assertRaises(ValueError):
            simulate_sequence(board, [{"direction": "diagonal", "lane": 0, "colour": "red", "ammo": 1}])
        with self.assertRaises(TypeError):
            simulate_sequence(board, [{"direction": "top_down", "lane": 0, "colour": "red", "ammo": True}])
        with self.assertRaises(ValueError):
            simulate_sequence(board, [{"direction": "top_down", "lane": 0, "colour": "", "ammo": 1}])

    def test_reachability_trace_lane_on_synthetic_board_keeps_advisory(self):
        """Chain reachability_auditor.trace_lane into the offline pipeline.
        Confirms pure lane tracing on in-memory board returns advisory status
        (no gameplay flags), board not mutated, and fail-closed TypeError/ValueError
        on invalid boards, cells, directions, or colours. No private fixtures.
        Offline/advisory only.
        """
        from reachability_auditor import trace_lane

        board = [
            ["red", "red", None],
            ["blue", None, "blue"],
            [None, "green", "green"],
        ]
        original = deepcopy(board)

        # Exposed matching run from (0,0) rightward for red
        result = trace_lane(board, (0, 0), "right", "red")
        self.assertEqual(result["status"], "MATCHING_RUN_THEN_BLOCKED")
        self.assertEqual(result["target_colour"], "red")
        self.assertEqual(result["exposed_matching_count"], 2)
        self.assertEqual(result["lane_length"], 3)
        self.assertIsNotNone(result.get("first_blocker"))
        # No gameplay flags present or true
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))
        # Board not mutated
        self.assertEqual(board, original)

        # Blocked case
        blocked = trace_lane(board, (0, 1), "down", "blue")
        self.assertIn(blocked["status"], ("BLOCKED_BY_DIFFERENT_COLOUR", "MATCHING_RUN_THEN_BLOCKED", "NO_MATCHING_TILES"))
        self.assertFalse(blocked.get("game_taps_enabled", False))

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            trace_lane("not a list", (0, 0), "right", "red")
        with self.assertRaises(ValueError):
            trace_lane([], (0, 0), "right", "red")
        with self.assertRaises(TypeError):
            trace_lane(board, (0, 0), "right", 123)
        with self.assertRaises(ValueError):
            trace_lane(board, (0, 0), "diagonal", "red")
        with self.assertRaises(ValueError):
            trace_lane(board, (10, 10), "right", "red")
        with self.assertRaises(TypeError):
            trace_lane([[True]], (0, 0), "right", "red")
        with self.assertRaises(ValueError):
            trace_lane([["red", ""]], (0, 0), "right", "red")

    def test_bonded_group_simulator_on_synthetic_state_keeps_flags_false(self):
        """Chain bonded_group_simulator.simulate_bonded_group into the offline pipeline.
        Confirms advisory dry-run on pure in-memory GameState (safety flags remain false,
        source state unchanged by default, inputs not mutated) and fail-closed
        TypeError/ValueError on invalid state, shooter id, or consume_state.
        No private fixtures. Offline/advisory only.
        """
        from bonded_group_simulator import simulate_bonded_group
        from game_state import GameState, Shooter

        a = Shooter("A", "red", 2, "right", -1, 0, accessible=True)
        b = Shooter("B", "red", 2, "right", -1, 1, accessible=True)
        a.bonded_ids = ["B"]
        b.bonded_ids = ["A"]
        state = GameState(
            board=[["red", "blue"], ["red", "red"]],
            shooters={"A": a, "B": b},
        )
        original_board = deepcopy(state.board)
        original_conveyor = list(state.conveyor)
        original_ammo = {k: v.ammo for k, v in state.shooters.items()}

        report = simulate_bonded_group(state, "A")
        self.assertEqual(report["status"], "SIMULATED")
        self.assertEqual(report["shooter_ids"], ["A", "B"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["source_state_unchanged"])
        # Source inputs not mutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.conveyor, original_conveyor)
        self.assertEqual(
            {k: v.ammo for k, v in state.shooters.items()},
            original_ammo,
        )

        # Capacity / not selectable remains advisory
        limited = GameState(
            board=[["red", "blue"], ["red", "red"]],
            shooters={
                "A": Shooter("A", "red", 2, "right", accessible=True, bonded_ids=["B"]),
                "B": Shooter("B", "red", 2, "right", accessible=True, bonded_ids=["A"]),
                **{
                    f"X{i}": Shooter(f"X{i}", "blue", 1, "right", accessible=False)
                    for i in range(4)
                },
            },
            conveyor=[f"X{i}" for i in range(4)],
        )
        not_sel = simulate_bonded_group(limited, "A")
        self.assertEqual(not_sel["status"], "GROUP_NOT_SELECTABLE")
        self.assertFalse(not_sel["game_taps_enabled"])
        self.assertFalse(not_sel["live_execution_allowed"])

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            simulate_bonded_group("not a state", "A")
        with self.assertRaises(TypeError):
            simulate_bonded_group(state, True)
        with self.assertRaises(TypeError):
            simulate_bonded_group(state, "")
        with self.assertRaises(ValueError):
            simulate_bonded_group(state, "UNKNOWN")
        with self.assertRaises(TypeError):
            simulate_bonded_group(state, "A", consume_state=1)
        with self.assertRaises(ValueError):
            bad = GameState(board=[], shooters={})
            simulate_bonded_group(bad, "A")

    def test_dynamic_board_simulator_on_synthetic_state_keeps_flags_false(self):
        """Chain dynamic_board_simulator.simulate_dynamic_board into the offline pipeline.
        Confirms advisory dry-run on pure in-memory GameState (safety flags remain false,
        source state unchanged by default, inputs not mutated, region graphs rebuilt)
        and fail-closed TypeError/ValueError on invalid state, shooter id, max_shots,
        or consume_state. No private fixtures. Offline/advisory only.
        """
        from dynamic_board_simulator import simulate_dynamic_board
        from game_state import GameState, Shooter

        shooter = Shooter("S1", "red", 3, "right", x=-1, y=0, accessible=True)
        state = GameState(
            board=[["red", "red", None], [None, "blue", "blue"]],
            shooters={"S1": shooter},
        )
        original_board = deepcopy(state.board)
        original_ammo = shooter.ammo

        report = simulate_dynamic_board(state, "S1")
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["source_state_unchanged"])
        self.assertTrue(report["source_state_integrity_checked"])
        self.assertTrue(report["dynamic_regions_rebuilt_after_removal"])
        self.assertGreaterEqual(report["pixels_removed"], 0)
        self.assertEqual(report["shooter_id"], "S1")
        # Source inputs not mutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["S1"].ammo, original_ammo)
        # Final board is a separate object
        self.assertIsNot(report["final_board"], state.board)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            simulate_dynamic_board("not a state", "S1")
        with self.assertRaises(ValueError):
            simulate_dynamic_board(state, "UNKNOWN")
        with self.assertRaises(ValueError):
            simulate_dynamic_board(state, "S1", max_shots=0)
        with self.assertRaises(ValueError):
            simulate_dynamic_board(state, "S1", max_shots=True)
        with self.assertRaises(TypeError):
            simulate_dynamic_board(state, "S1", consume_state=1)
        with self.assertRaises(ValueError):
            bad = GameState(board=[], shooters={})
            simulate_dynamic_board(bad, "S1")

    def test_evolving_board_planner_on_synthetic_state_keeps_flags_false(self):
        """Chain evolving_board_planner.plan_evolving_board into the offline pipeline.
        Confirms advisory beam-search plan on pure in-memory GameState (safety flags
        remain false, source state unchanged, inputs not mutated, blockers include
        conveyor and dynamic accessibility notes) and fail-closed TypeError/ValueError
        on invalid state or search parameters. No private fixtures. Offline/advisory only.
        """
        from evolving_board_planner import plan_evolving_board
        from game_state import GameState, Shooter

        state = GameState(
            board=[["red", "red", None], [None, "blue", "blue"]],
            shooters={
                "S1": Shooter("S1", "red", 3, "right", accessible=True),
            },
        )
        original_board = deepcopy(state.board)
        original_ammo = state.shooters["S1"].ammo

        report = plan_evolving_board(state, max_nodes=50, beam_width=5)
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["source_state_unchanged"])
        self.assertTrue(report["source_state_integrity_checked"])
        self.assertFalse(report["full_level_complete"])
        self.assertIn("CONVEYOR_SCHEDULE_NOT_VALIDATED", report["blockers"])
        self.assertIn("DYNAMIC_ACCESSIBILITY_UNVERIFIED", report["blockers"])
        self.assertIsInstance(report["sequence"], list)
        self.assertGreaterEqual(report["nodes_examined"], 0)
        # Source inputs not mutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["S1"].ammo, original_ammo)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            plan_evolving_board("not a state")
        with self.assertRaises(ValueError):
            bad = GameState(board=[], shooters={})
            plan_evolving_board(bad)
        with self.assertRaises(TypeError):
            plan_evolving_board(state, max_nodes=True)
        with self.assertRaises(ValueError):
            plan_evolving_board(state, max_nodes=0)
        with self.assertRaises(TypeError):
            plan_evolving_board(state, beam_width="wide")
        with self.assertRaises(ValueError):
            plan_evolving_board(state, max_depth=0)
        with self.assertRaises(TypeError):
            plan_evolving_board(state, accessibility_resolver="not callable")

    def test_capacity_aware_evolving_schedule_on_synthetic_state_keeps_flags_false(self):
        """Chain capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule
        into the offline pipeline. Confirms advisory capacity-aware schedule on pure
        in-memory GameState (safety flags remain false, source state unchanged,
        inputs not mutated, blockers include uncalibrated timing and dynamic
        accessibility) and fail-closed TypeError/ValueError on invalid state,
        config, or search parameters. No private fixtures. Offline/advisory only.
        """
        from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
        from game_state import GameState, Shooter
        from conveyor_simulator import SimulatorConfig

        state = GameState(
            board=[["red", "red", None], [None, "blue", "blue"]],
            shooters={
                "S1": Shooter("S1", "red", 3, "right", accessible=True),
            },
        )
        original_board = deepcopy(state.board)
        original_ammo = state.shooters["S1"].ammo

        report = plan_capacity_aware_evolving_schedule(
            state, max_nodes=40, beam_width=4
        )
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["source_state_unchanged"])
        self.assertTrue(report["source_state_integrity_checked"])
        self.assertFalse(report["full_level_complete"])
        self.assertFalse(report["live_level_completion_verified"])
        self.assertIn("DYNAMIC_ACCESSIBILITY_UNVERIFIED", report["blockers"])
        self.assertIn("CONVEYOR_TIMING_UNCALIBRATED", report["blockers"])
        self.assertIsInstance(report["batches"], list)
        self.assertIsInstance(report["board_plan"]["sequence"], list)
        # Source inputs not mutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["S1"].ammo, original_ammo)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule("not a state")
        with self.assertRaises(ValueError):
            bad = GameState(board=[], shooters={})
            plan_capacity_aware_evolving_schedule(bad)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(state, config="not a config")
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(state, max_nodes=True)
        with self.assertRaises(ValueError):
            plan_capacity_aware_evolving_schedule(state, max_nodes=0)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(state, beam_width="wide")
        with self.assertRaises(ValueError):
            plan_capacity_aware_evolving_schedule(state, max_depth=0)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(state, accessibility_resolver="not callable")
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(state, board_plan="not a dict")

    def test_multi_batch_schedule_on_synthetic_records_keeps_flags_false(self):
        """Chain multi_batch_planner.simulate_batch_schedule into the offline pipeline.
        Confirms advisory multi-batch schedule on pure in-memory shooter records and
        batches (safety flags remain false, inputs not mutated, schedule_valid True
        for simple valid case, limitations noted) and fail-closed TypeError/ValueError
        on invalid records, batches, storage_occupied, or config. No private fixtures.
        Offline/advisory only.
        """
        from multi_batch_planner import simulate_batch_schedule
        from conveyor_simulator import SimulatorConfig
        from copy import deepcopy

        shooter_records = [
            {"id": "s1", "group_id": "g1", "ammo": 3, "color": "red"},
            {"id": "s2", "group_id": "g1", "ammo": 2, "color": "red"},
        ]
        batches = [
            {"groups": ["g1"], "shots": {"s1": 1, "s2": 1}},
        ]
        original_records = deepcopy(shooter_records)
        original_batches = deepcopy(batches)

        report = simulate_batch_schedule(shooter_records, batches)
        self.assertTrue(report.get("schedule_valid"))
        self.assertFalse(report.get("live_execution_allowed", True))
        self.assertFalse(report.get("gameplay_actions_performed", True))
        self.assertFalse(report.get("live_actions_performed", True))
        self.assertFalse(report.get("live_taps_enabled", True))
        self.assertFalse(report.get("timing_calibrated_to_game", True))
        self.assertIsInstance(report.get("batch_reports"), list)
        self.assertGreaterEqual(report.get("batches_completed", 0), 1)
        self.assertIn("limitations", report)
        # Inputs not mutated
        self.assertEqual(shooter_records, original_records)
        self.assertEqual(batches, original_batches)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            simulate_batch_schedule("not a list", batches)
        with self.assertRaises(TypeError):
            simulate_batch_schedule(shooter_records, "not a list")
        with self.assertRaises(TypeError):
            simulate_batch_schedule([{"id": "s1"}], batches, storage_occupied="bad")
        with self.assertRaises(TypeError):
            simulate_batch_schedule(shooter_records, batches, config="not a config")
        with self.assertRaises(TypeError):
            simulate_batch_schedule(shooter_records, batches, allow_storage_reactivation="yes")
        # Non-dict in list
        with self.assertRaises(TypeError):
            simulate_batch_schedule(["not a dict"], batches)
        with self.assertRaises(TypeError):
            simulate_batch_schedule(shooter_records, ["not a dict"])



    def test_dynamic_multi_batch_on_synthetic_state_keeps_flags_false(self):
        """Chain dynamic_multi_batch.simulate_dynamic_multi_batch into the offline pipeline.
        Confirms advisory dynamic multi-batch simulation on pure in-memory GameState
        (evidence_verified / live_execution_allowed / gameplay_actions_performed /
        game_taps_enabled remain false), source state unchanged, schedule_valid for
        simple valid case, limitations noted, and fail-closed TypeError/ValueError
        on invalid state, batches, or config. No private fixtures. Offline/advisory only.
        """
        from dynamic_multi_batch import simulate_dynamic_multi_batch
        from conveyor_simulator import SimulatorConfig
        from copy import deepcopy

        board = [
            ["red", "red", None],
            ["blue", None, "blue"],
            [None, "green", "green"],
        ]
        s1 = Shooter(
            id="s1", color="red", ammo=3, direction="up",
            bonded_ids=["s2"], group_id="g1", accessible=True,
        )
        s2 = Shooter(
            id="s2", color="red", ammo=2, direction="up",
            bonded_ids=["s1"], group_id="g1", accessible=True,
        )
        state = GameState(board=board, shooters={"s1": s1, "s2": s2})
        batches = [{"groups": ["g1"]}]
        original_board = deepcopy(state.board)
        original_ammo = state.shooters["s1"].ammo

        report = simulate_dynamic_multi_batch(state, batches)
        self.assertEqual(report.get("status"), "SIMULATED")
        self.assertTrue(report.get("schedule_valid"))
        self.assertFalse(report.get("evidence_verified", True))
        self.assertFalse(report.get("live_execution_allowed", True))
        self.assertFalse(report.get("gameplay_actions_performed", True))
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertTrue(report.get("source_state_unchanged"))
        self.assertTrue(report.get("source_state_integrity_checked"))
        self.assertFalse(report.get("full_level_complete", True))
        self.assertFalse(report.get("live_level_completion_verified", True))
        self.assertFalse(report.get("conveyor_timing_calibrated", True))
        self.assertIsInstance(report.get("group_simulations"), list)
        self.assertIn("limitations", report)
        # Source inputs not mutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["s1"].ammo, original_ammo)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch("not a state", batches)
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(state, "not a list")
        with self.assertRaises(ValueError):
            bad = GameState(board=[], shooters={})
            simulate_dynamic_multi_batch(bad, batches)
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(state, batches, config="not a config")
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(state, batches, allow_storage_reactivation="yes")
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(state, batches, accessibility_resolver="not callable")
        # Non-dict batch yields incomplete simulation (fail-closed advisory)
        bad_report = simulate_dynamic_multi_batch(state, ["not a dict"])
        self.assertEqual(bad_report.get("status"), "SIMULATION_INCOMPLETE")
        self.assertFalse(bad_report.get("schedule_valid"))
        self.assertEqual(bad_report.get("failure", {}).get("reason"), "BATCH_MUST_BE_A_MAPPING")
        self.assertFalse(bad_report.get("game_taps_enabled", True))




    def test_powerup_planner_on_synthetic_state_keeps_actions_false(self):
        """Chain powerup_planner.evaluate_powerup_candidates into the offline pipeline.
        Confirms advisory power-up candidates on pure in-memory GameState and
        PowerUpInventory (game_action_performed / purchase_performed remain false,
        state and inventory unchanged, candidates ranked by estimated impact,
        and fail-closed TypeError/ValueError on invalid state or inventory).
        No private fixtures. Offline/advisory only.
        """
        from powerup_planner import evaluate_powerup_candidates
        from powerups import PowerUpInventory
        from copy import deepcopy

        state = make_synthetic_state()
        state.colour_mappings_verified = False
        state.colour_mappings_verified = False
        original_board = deepcopy(state.board)
        original_ammo = state.shooters["s1"].ammo

        inventory = PowerUpInventory(
            gold=100,
            prices={"angel_slime": 50, "dragon_roar": 40, "magic_glove": 30},
            charges={"angel_slime": 1, "dragon_roar": 0},
        )
        original_gold = inventory.gold
        original_charges = deepcopy(inventory.charges)

        result = evaluate_powerup_candidates(state, inventory)
        self.assertTrue(result.get("eligible"))
        self.assertFalse(result.get("game_action_performed", True))
        self.assertTrue(result.get("state_unchanged"))
        self.assertTrue(result.get("inventory_unchanged"))
        self.assertIsInstance(result.get("candidates"), list)
        self.assertIsInstance(result.get("board_colour_counts"), dict)
        # No state or inventory mutation
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["s1"].ammo, original_ammo)
        self.assertEqual(inventory.gold, original_gold)
        self.assertEqual(inventory.charges, original_charges)
        # All candidates report no action
        for cand in result["candidates"]:
            self.assertFalse(cand.get("game_action_performed", True))

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates("not a state", inventory)
        # Non-PowerUpInventory returns ineligible without action
        non_inv = evaluate_powerup_candidates(state, "not an inventory")
        self.assertFalse(non_inv.get("eligible"))
        self.assertEqual(non_inv.get("reason"), "INVALID_RESOURCE_STATE")
        self.assertFalse(non_inv.get("game_action_performed", True))
        # Invalid inventory (validation fails) returns ineligible without action
        bad_inv = PowerUpInventory(gold=-1)
        bad_result = evaluate_powerup_candidates(state, bad_inv)
        self.assertFalse(bad_result.get("eligible"))
        self.assertEqual(bad_result.get("reason"), "INVALID_RESOURCE_STATE")
        self.assertFalse(bad_result.get("game_action_performed", True))
        # Empty board still advisory
        empty_state = GameState(board=[], shooters={})
        empty_result = evaluate_powerup_candidates(empty_state, inventory)
        self.assertTrue(empty_result.get("eligible"))
        self.assertFalse(empty_result.get("game_action_performed", True))
        self.assertEqual(empty_result.get("board_colour_counts"), {})

    def test_shooter_order_planner_on_synthetic_board_keeps_actions_false(self):
        """Chain shooter_order_planner.plan_orders into the offline pipeline.
        Confirms advisory order search on pure in-memory board and shooter dicts
        (gameplay_actions_performed remains false, inputs not mutated, orders
        evaluated, best result advisory, and fail-closed TypeError/ValueError
        on invalid board, shooters, or capacity). No private fixtures.
        Offline/advisory only.
        """
        from shooter_order_planner import plan_orders

        board = [["cyan"], ["white"], ["cyan"]]
        original_board = deepcopy(board)
        shooters = [
            {
                "id": "cyan_first",
                "direction": "top_down",
                "lane": 0,
                "colour": "cyan",
                "ammo": 5,
            },
            {
                "id": "white_middle",
                "direction": "top_down",
                "lane": 0,
                "colour": "white",
                "ammo": 5,
            },
            {
                "id": "cyan_last",
                "direction": "top_down",
                "lane": 0,
                "colour": "cyan",
                "ammo": 5,
            },
        ]
        original_shooters = deepcopy(shooters)

        plan = plan_orders(board, shooters)
        self.assertFalse(plan.get("gameplay_actions_performed", True))
        self.assertGreater(plan.get("orders_evaluated", 0), 0)
        self.assertIsInstance(plan.get("best_shooter_order"), list)
        self.assertIsInstance(plan.get("best_result"), dict)
        self.assertIn("total_pixels_removed", plan["best_result"])
        # Inputs not mutated
        self.assertEqual(board, original_board)
        self.assertEqual(shooters, original_shooters)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            plan_orders("not a board", shooters)
        with self.assertRaises(TypeError):
            plan_orders(board, "not a list")
        with self.assertRaises(TypeError):
            plan_orders(board, shooters, conveyor_capacity="five")
        with self.assertRaises(ValueError):
            plan_orders(board, [])  # empty shooters
        with self.assertRaises(ValueError):
            too_many = shooters * 3
            plan_orders(board, too_many, conveyor_capacity=2)
        # Duplicate ID fails
        dup = deepcopy(shooters)
        dup[1]["id"] = dup[0]["id"]
        with self.assertRaises(ValueError):
            plan_orders(board, dup)




    def test_multi_batch_candidate_planner_on_synthetic_state_keeps_flags_false(self):
        """Chain multi_batch_candidate_planner.plan_multi_batch_candidates into the offline pipeline.
        Confirms advisory capacity-aware multi-batch candidate search on pure in-memory GameState
        (evidence_verified / live_execution_allowed / gameplay_actions_performed / game_taps_enabled
        remain false, source state unchanged, schedule_valid for simple accessible group cases,
        limitations and blockers noted, inputs not mutated, and fail-closed TypeError/ValueError
        on invalid state or max_candidates). No private fixtures. Offline/advisory only.
        """
        from multi_batch_candidate_planner import plan_multi_batch_candidates
        from conveyor_simulator import SimulatorConfig

        state = GameState(
            board=[["red", None]],
            shooters={
                "s1": Shooter(
                    id="s1", color="red", ammo=1, direction="up",
                    group_id="g1", accessible=True,
                ),
            },
        )
        original_board = deepcopy(state.board)
        original_ammo = state.shooters["s1"].ammo

        result = plan_multi_batch_candidates(state, max_candidates=20)
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertTrue(result.get("source_state_unchanged"))
        self.assertGreaterEqual(result.get("accessible_group_count", 0), 1)
        self.assertGreaterEqual(result.get("candidate_count", 0), 1)
        self.assertIn("limitations", result)
        self.assertIsInstance(result.get("completion"), dict)
        self.assertFalse(result["completion"].get("full_level_complete", True))
        # Inputs not mutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["s1"].ammo, original_ammo)

        # Empty / no accessible groups still advisory and fail-closed safe
        empty = GameState(board=[[None]], shooters={})
        empty_result = plan_multi_batch_candidates(empty)
        self.assertEqual(empty_result.get("status"), "NO_ACCESSIBLE_GROUPS")
        self.assertFalse(empty_result.get("game_taps_enabled", True))
        self.assertTrue(empty_result.get("source_state_unchanged"))

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates("not a state")
        with self.assertRaises(ValueError):
            plan_multi_batch_candidates(state, max_candidates=0)
        with self.assertRaises(ValueError):
            plan_multi_batch_candidates(state, max_candidates=-1)
        with self.assertRaises(ValueError):
            plan_multi_batch_candidates(state, max_candidates="many")
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(state, config="not a config")

    def test_snapshot_sync_on_synthetic_metadata_keeps_flags_false(self):
        """Chain snapshot_sync.synchronise_audit into the offline pipeline.
        Confirms advisory sync report on pure in-memory board/observation dicts
        (game_taps_enabled remains false, inputs not mutated, fail-closed TypeError
        on non-dict inputs, and freshness check is advisory only).
        No private fixtures. Offline/advisory only.
        """
        from datetime import datetime, timedelta, timezone
        from snapshot_sync import synchronise_audit, validate_capture_freshness

        now = datetime.now(timezone.utc)
        board = {
            "snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "synthetic-session-001",
            "timestamp_identified": True,
            "captured_at": (now - timedelta(seconds=10)).isoformat(),
        }
        observations = {
            "board_snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "synthetic-session-001",
            "timestamp_identified": True,
            "captured_at": (now - timedelta(seconds=20)).isoformat(),
            "same_board_state_confirmed": True,
        }
        original_board = deepcopy(board)
        original_obs = deepcopy(observations)

        report = synchronise_audit(board, observations)
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertIn("synchronised", report)
        self.assertIn("capture_freshness", report)
        self.assertIn("checks", report)
        self.assertIn("warning", report)
        # Safety is independent of whether metadata happens to match
        self.assertFalse(report["game_taps_enabled"])
        # Inputs not mutated
        self.assertEqual(board, original_board)
        self.assertEqual(observations, original_obs)

        # Mismatched IDs still advisory and taps disabled
        mismatched = deepcopy(observations)
        mismatched["board_snapshot_id"] = "sha256:" + "b" * 64
        mismatch_report = synchronise_audit(board, mismatched)
        self.assertFalse(mismatch_report.get("synchronised", True))
        self.assertFalse(mismatch_report.get("game_taps_enabled", True))

        # Freshness helper is pure and advisory
        freshness = validate_capture_freshness(
            board["captured_at"],
            observations["captured_at"],
            now=now,
        )
        self.assertIsInstance(freshness, dict)
        self.assertIn("fresh", freshness)
        self.assertFalse(freshness.get("game_taps_enabled", True) if "game_taps_enabled" in freshness else False)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            synchronise_audit("not a dict", observations)
        with self.assertRaises(TypeError):
            synchronise_audit(board, "not a dict")
        with self.assertRaises(TypeError):
            synchronise_audit(None, observations)
        with self.assertRaises(TypeError):
            validate_capture_freshness(123, "2026-01-01T00:00:00+00:00")
        with self.assertRaises(ValueError):
            validate_capture_freshness(
                board["captured_at"],
                observations["captured_at"],
                now=datetime(2026, 1, 1),  # naive datetime
            )
        with self.assertRaises(ValueError):
            validate_capture_freshness(
                board["captured_at"],
                observations["captured_at"],
                max_age_seconds=-1,
            )

    def test_observation_pipeline_on_synthetic_observations_keeps_flags_false(self):
        """Chain observation_pipeline.evaluate_observations into the offline pipeline.
        Confirms advisory transition report on pure in-memory observation dicts
        (transition_verified / tile_removals_verified / game_taps_enabled remain
        false, inputs not mutated, appropriate statuses for unchanged and interior
        change cases, and fail-closed TypeError on invalid inputs).
        No private fixtures. Offline/advisory only.
        """
        from observation_pipeline import evaluate_observations

        def make_observation(board, image_size=(1080, 2220),
                             grid_size=(35, 35), bounds=(201, 431, 881, 1113)):
            return {
                "board": board,
                "image_size": list(image_size),
                "grid_size": list(grid_size),
                "bounds": list(bounds),
            }

        board = [["white"] * 3 for _ in range(3)]
        previous = make_observation(board)
        current = make_observation([row[:] for row in board])
        original_previous = deepcopy(previous)
        original_current = deepcopy(current)

        result = evaluate_observations(previous, current)
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("status"), "NO_BOARD_CHANGE")
        self.assertFalse(result.get("transition_verified", True))
        self.assertFalse(result.get("tile_removals_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertEqual(result.get("changed_cells"), 0)
        # Inputs not mutated
        self.assertEqual(previous, original_previous)
        self.assertEqual(current, original_current)

        # Interior change remains advisory and needs review
        changed_board = [row[:] for row in board]
        changed_board[1][1] = "green"
        changed = make_observation(changed_board)
        original_changed = deepcopy(changed)
        interior_result = evaluate_observations(previous, changed)
        self.assertEqual(interior_result.get("status"), "INTERIOR_CHANGE_NEEDS_REVIEW")
        self.assertFalse(interior_result.get("transition_verified", True))
        self.assertFalse(interior_result.get("tile_removals_verified", True))
        self.assertFalse(interior_result.get("game_taps_enabled", True))
        self.assertGreater(interior_result.get("changed_cells", 0), 0)
        self.assertEqual(changed, original_changed)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            evaluate_observations("not a dict", current)
        with self.assertRaises(TypeError):
            evaluate_observations(previous, None)
        with self.assertRaises(TypeError):
            evaluate_observations([], [])
        with self.assertRaises(TypeError):
            evaluate_observations(previous, "not-a-dict")


    def test_planning_gate_on_synthetic_report_keeps_flags_false(self):
        """Chain planning_gate.evaluate_planning into the offline pipeline.
        Confirms advisory report on pure in-memory incomplete report dict
        (planning_evidence_verified / gameplay_verified / game_taps_enabled /
        actions_performed remain false, inputs not mutated, decision is
        NO_VERIFIED_PLANNING_CANDIDATES, and fail-closed TypeError on invalid
        inputs). No private fixtures. Offline/advisory only.
        """
        from planning_gate import evaluate_planning

        report = {
            "results": [],
            "board_snapshot_id": None,
            "capture_session_id": None,
            "captured_at": None,
            "timestamp_identified": False,
            "same_board_state_confirmed": False,
            "conveyor_identity_verified": False,
            "gameplay_verified": False,
        }
        original = deepcopy(report)

        result = evaluate_planning(report)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("planning_evidence_verified", True))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("actions_performed", True))
        self.assertEqual(result.get("decision"), "NO_VERIFIED_PLANNING_CANDIDATES")
        self.assertEqual(result.get("counts", {}).get("eligible_scenarios"), 0)
        # Input not mutated
        self.assertEqual(report, original)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            evaluate_planning("not a dict")
        with self.assertRaises(TypeError):
            evaluate_planning(report, candidate_report="not a dict")
        with self.assertRaises(TypeError):
            evaluate_planning(report, conveyor_calibration=42)
        with self.assertRaises(TypeError):
            evaluate_planning(None)

    def test_readiness_coordinator_on_synthetic_state_keeps_flags_false(self):
        """Chain readiness_coordinator.assess into the offline pipeline.
        Confirms advisory readiness report on pure in-memory GameState and
        empty evidence dicts (game_taps_enabled / autonomous_play_ready remain
        false, inputs not mutated, diagnostic_ready depends on board size and
        validity, and fail-closed TypeError on invalid inputs).
        No private fixtures. Offline/advisory only.
        """
        from readiness_coordinator import assess

        state = make_synthetic_state()
        state.colour_mappings_verified = False
        original_board = deepcopy(state.board)
        original_shooters = deepcopy(state.shooters)
        audit = {}
        calibration = {}
        identity = {}
        firing = {}
        original_audit = deepcopy(audit)

        result = assess(state, audit, calibration, identity, firing)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("autonomous_play_ready", True))
        self.assertIn("checks", result)
        self.assertIn("diagnostic_ready", result)
        # Small synthetic board is not 35x35 / 1225 tiles
        self.assertFalse(result["diagnostic_ready"])
        self.assertFalse(result["checks"]["board_dimensions_35x35"])
        self.assertFalse(result["checks"]["all_1225_starting_tiles_preserved"])
        # Inputs not mutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters, original_shooters)
        self.assertEqual(audit, original_audit)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            assess("not a state", audit, calibration, identity, firing)
        with self.assertRaises(TypeError):
            assess(state, "not a dict", calibration, identity, firing)
        with self.assertRaises(TypeError):
            assess(state, audit, [], identity, firing)
        with self.assertRaises(TypeError):
            assess(state, audit, calibration, None, firing)
        with self.assertRaises(TypeError):
            assess(state, audit, calibration, identity, 42)


if __name__ == "__main__":
    unittest.main()

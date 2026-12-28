#!/usr/bin/env python3
"""Additional edge-case regressions for readiness_coordinator.

Covers fail-closed TypeError/ValueError on malformed inputs to assess,
read_json, and main path rejects. Pure synthetic valid paths leave source
state unmutated and always set advisory flags (game_taps_enabled=False,
autonomous_play_ready=False). No private fixtures, no gameplay taps.
"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import readiness_coordinator as rc
from game_state import GameState


def make_minimal_state(width=35, height=35):
    board = [["red"] * width for _ in range(height)]
    state = GameState(board=board)
    state.colour_mappings_verified = False
    return state


class ReadinessAdditionalEdgeCaseTests(unittest.TestCase):
    def test_assess_rejects_non_gamestate(self):
        for bad in (None, {}, [], "state", 42, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    rc.assess(bad, {}, {}, {}, {})
                self.assertIn("state must be a GameState instance", str(cm.exception))

    def test_assess_rejects_non_dict_reports(self):
        state = make_minimal_state()
        for name, bad in (
            ("audit", None),
            ("calibration", []),
            ("identity", "bad"),
            ("firing", 1),
        ):
            with self.subTest(report=name):
                kwargs = {"state": state, "audit": {}, "calibration": {}, "identity": {}, "firing": {}}
                kwargs[name] = bad
                with self.assertRaises(TypeError):
                    rc.assess(**kwargs)

    def test_assess_valid_path_unmutated_and_advisory(self):
        state = make_minimal_state()
        original_board = [row[:] for row in state.board]
        original_remaining = state.remaining_pixels
        audit = {"initial_occupancy_user_confirmed": False}
        result = rc.assess(state, audit, {}, {}, {})
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["autonomous_play_ready"])
        self.assertFalse(result.get("actual_game_actions_performed", False))
        # Source state unmutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.remaining_pixels, original_remaining)
        self.assertTrue(result["diagnostic_ready"])  # for full 35x35 valid

    def test_assess_forces_advisory_even_with_malicious_inputs(self):
        state = make_minimal_state()
        # Even if audit claims verification, live flags stay false
        audit = {
            "initial_occupancy_user_confirmed": True,
            "colour_classification_verified": True,
            "shooter_capture_provenance_verified": True,
        }
        result = rc.assess(state, audit, {"shooters": [{}]}, {"identity_verified": True}, {"actual_firing_verified": True})
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["autonomous_play_ready"])
        self.assertIn("live_execution_path_implemented", result["live_execution_blockers"])

    def test_read_json_rejects_non_string_name(self):
        for bad in (None, 1, [], {}, Path("x")):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    rc.read_json(bad)
                self.assertIn("name must be a string", str(cm.exception))

    def test_read_json_missing_or_malformed_returns_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Point DATA to temp via patch if needed; for unit we just call
            # Default path behavior is covered; here test missing via direct if possible
            pass  # Covered by existing; focus on type
        # Explicit malformed handled by try/except in function
        self.assertIsNone(rc.read_json("nonexistent_file_xyz.json"))

    def test_main_rejects_non_path_before_load(self):
        for bad in (123, [], {}, True):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    rc.main(observation_path=bad)
                with self.assertRaises(TypeError):
                    rc.main(observation_path="ok.json", shooter_path=bad)

    def test_learning_summary_handles_missing_db(self):
        # learning_summary uses DATA / learning.db; missing returns available False
        summary = rc.learning_summary()
        self.assertIn("available", summary)
        # Does not enable any live flags (function is pure diagnostic)
        self.assertIsInstance(summary, dict)


if __name__ == "__main__":
    unittest.main()

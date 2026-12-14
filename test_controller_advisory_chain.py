#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for controller.SlimeController.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from controller import SlimeController
from occupancy_mask import build_occupancy_mask


class ControllerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.tmpdir.name)
        # Minimal synthetic orchestration report that does not claim verification
        self.report = {
            "decision": "NO_PLAN_AVAILABLE",
            "evidence": {"evidence_gate_passed": False},
            "planner": {},
        }
        (self.data_dir / "orchestration_latest.json").write_text(
            json.dumps(self.report), encoding="utf-8"
        )
        self.controller = SlimeController(data_dir=self.data_dir)
        self.original_report = copy.deepcopy(self.report)
        # Independent board for occupancy
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_synthetic_controller_advisory_chain(self):
        """Extend synthetic offline pipeline with SlimeController.status / execute
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory status (tap_enabled, gameplay_ready, touch_injection,
        gameplay_actions_performed remain False), inputs not mutated, occupancy
        provisional, and fail-closed on invalid commands. No private fixtures.
        Offline/advisory only.
        """
        status = self.controller.status()
        self.assertIsInstance(status, dict)
        self.assertFalse(status["tap_enabled"])
        self.assertFalse(status["gameplay_ready"])
        self.assertFalse(status["touch_injection"])
        self.assertFalse(status["gameplay_actions_performed"])
        self.assertFalse(status["plan_available"])
        self.assertEqual(status["mode"], "PLAN_ONLY")
        self.assertEqual(status["decision"], "NO_PLAN_AVAILABLE")
        self.assertFalse(status["evidence_gate_passed"])

        # Report file is never mutated by status
        loaded = json.loads((self.data_dir / "orchestration_latest.json").read_text(encoding="utf-8"))
        self.assertEqual(loaded, self.original_report)

        # Chain to occupancy_mask on an independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed on invalid execute commands
        bad = self.controller.execute(None)
        self.assertFalse(bad["accepted"])
        self.assertFalse(bad["touch_events_sent"])
        self.assertFalse(bad["live_execution_allowed"])
        self.assertIn("must be a string", bad["reason"])

        bad_empty = self.controller.execute("   ")
        self.assertFalse(bad_empty["accepted"])
        self.assertFalse(bad_empty["touch_events_sent"])
        self.assertFalse(bad_empty["live_execution_allowed"])

        bad_unknown = self.controller.execute("UNKNOWN")
        self.assertFalse(bad_unknown["accepted"])
        self.assertFalse(bad_unknown["touch_events_sent"])
        self.assertFalse(bad_unknown["live_execution_allowed"])

        # TAP is always rejected
        tap = self.controller.execute("TAP")
        self.assertFalse(tap["accepted"])
        self.assertFalse(tap["touch_events_sent"])
        self.assertFalse(tap["live_execution_allowed"])
        self.assertIn("disabled", tap["reason"])

        # STATUS remains advisory
        status2 = self.controller.execute("STATUS")
        self.assertFalse(status2["tap_enabled"])
        self.assertFalse(status2["gameplay_actions_performed"])

        # PAUSE / RESUME do not enable taps
        pause = self.controller.execute("PAUSE")
        self.assertTrue(pause["accepted"])
        self.assertTrue(self.controller.paused)
        resume = self.controller.execute("RESUME")
        self.assertTrue(resume["accepted"])
        self.assertFalse(self.controller.paused)
        final_status = self.controller.status()
        self.assertFalse(final_status["tap_enabled"])
        self.assertFalse(final_status["gameplay_actions_performed"])

        # TypeError on bad data_dir at construction
        with self.assertRaises(TypeError):
            SlimeController(data_dir=123)

    def test_controller_plan_advisory(self):
        """PLAN path remains advisory and does not claim live execution.
        Without full observation files the orchestration call fails closed.
        """
        result = self.controller.execute("PLAN")
        self.assertFalse(result["accepted"])
        self.assertFalse(result["touch_events_sent"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_actions_performed"])
        self.assertIn("error", result)
        # Even on failure the safety flags stay false
        self.assertFalse(result.get("plan_available", False))


if __name__ == "__main__":
    unittest.main()

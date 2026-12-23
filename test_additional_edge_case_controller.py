import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from controller import SlimeController


class ControllerAdditionalEdgeCaseTests(unittest.TestCase):
    def test_status_returns_empty_on_malformed_report_json(self):
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "orchestration_latest.json"
            report_path.write_text("not-valid-json {")
            controller = SlimeController(data_dir=directory)
            status = controller.status()

        self.assertIsInstance(status, dict)
        self.assertEqual(status["mode"], "PLAN_ONLY")
        self.assertFalse(status["gameplay_ready"])
        self.assertFalse(status["tap_enabled"])
        self.assertFalse(status["plan_available"])
        self.assertFalse(status["touch_injection"])
        self.assertFalse(status["gameplay_actions_performed"])

    def test_status_returns_empty_on_non_dict_report(self):
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "orchestration_latest.json"
            report_path.write_text(json.dumps(["not", "a", "dict"]))
            controller = SlimeController(data_dir=directory)
            status = controller.status()

        self.assertFalse(status["plan_available"])
        self.assertEqual(status["decision"], "NO_REPORT")
        self.assertFalse(status["evidence_gate_passed"])

    def test_plan_exception_is_fail_closed_with_no_live_actions(self):
        with tempfile.TemporaryDirectory() as directory:
            controller = SlimeController(data_dir=directory)
            with patch("orchestration.run_orchestration", side_effect=RuntimeError("synthetic failure")):
                result = controller.execute("PLAN")

        self.assertFalse(result["accepted"])
        self.assertIn("RuntimeError", result["error"])
        self.assertFalse(result["touch_events_sent"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_actions_performed"])

    def test_resume_after_pause_allows_plan_again(self):
        with tempfile.TemporaryDirectory() as directory:
            controller = SlimeController(data_dir=directory)
            controller.execute("PAUSE")
            self.assertTrue(controller.paused)
            resume = controller.execute("RESUME")
            self.assertTrue(resume["accepted"])
            self.assertFalse(controller.paused)

            fake_report = {
                "planner": {},
                "decision": "NO_PLAN",
                "evidence": {"evidence_gate_passed": False},
            }
            with patch("orchestration.run_orchestration", return_value=fake_report):
                result = controller.execute("PLAN")

        self.assertTrue(result["accepted"])
        self.assertFalse(result["plan_available"])
        self.assertFalse(result["touch_events_sent"])

    def test_status_and_execute_never_enable_taps_even_with_malicious_report(self):
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "orchestration_latest.json"
            report_path.write_text(json.dumps({
                "gameplay_ready": True,
                "game_taps_enabled": True,
                "tap_enabled": True,
                "touch_injection": True,
                "decision": "VERIFIED_PLAN_AVAILABLE_BUT_LIVE_ACTIONS_DISABLED",
                "evidence": {"evidence_gate_passed": True},
                "planner": {"recommended_group": ["X"]},
            }))
            controller = SlimeController(data_dir=directory)
            status = controller.status()
            tap = controller.execute("TAP")

        self.assertFalse(status["gameplay_ready"])
        self.assertFalse(status["tap_enabled"])
        self.assertFalse(status["touch_injection"])
        self.assertTrue(status["plan_available"])  # advisory only
        self.assertFalse(tap["accepted"])
        self.assertFalse(tap["live_execution_allowed"])
        self.assertFalse(tap["touch_events_sent"])


if __name__ == "__main__":
    unittest.main()

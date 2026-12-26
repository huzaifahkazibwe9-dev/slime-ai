import unittest
from pathlib import Path

from game_state import GameState
from orchestration import (
    evidence_status,
    run_multi_batch_diagnostic,
    run_evolving_board_diagnostic,
    run_capacity_aware_evolving_diagnostic,
    run_orchestration,
)


class OrchestrationAdditionalEdgeCaseTests(unittest.TestCase):
    def _empty_state(self):
        return GameState(board=[[None]], shooters={})

    def test_evidence_status_rejects_non_dict_reports(self):
        for bad in ( [], "string", 1, True, 0.5 ):
            with self.assertRaises(TypeError):
                evidence_status(bad, {}, {}, {})
            with self.assertRaises(TypeError):
                evidence_status({}, bad, {}, {})
            with self.assertRaises(TypeError):
                evidence_status({}, {}, bad, {})
            with self.assertRaises(TypeError):
                evidence_status({}, {}, {}, bad)

    def test_evidence_status_rejects_non_bool_shooter_flag(self):
        with self.assertRaises(TypeError):
            evidence_status({}, {}, {}, {}, shooter_capture_verified="yes")
        with self.assertRaises(TypeError):
            evidence_status({}, {}, {}, {}, shooter_capture_verified=1)

    def test_evidence_status_always_disables_taps_and_actions(self):
        result = evidence_status(None, None, None, None)
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["actions_performed"])
        self.assertFalse(result["evidence_gate_passed"])
        self.assertIsInstance(result["checks"], dict)

        # Even with malicious True values inside reports, taps stay False
        malicious = {
            "game_taps_enabled": True,
            "actions_performed": True,
            "gameplay_verified": True,
        }
        result2 = evidence_status(malicious, malicious, malicious, malicious)
        self.assertFalse(result2["game_taps_enabled"])
        self.assertFalse(result2["actions_performed"])

    def test_run_multi_batch_diagnostic_rejects_non_state(self):
        for bad in (None, {}, [], "state", 1):
            with self.assertRaises(TypeError):
                run_multi_batch_diagnostic(bad)

    def test_run_evolving_board_diagnostic_rejects_non_state(self):
        for bad in (None, {}, [], "state"):
            with self.assertRaises(TypeError):
                run_evolving_board_diagnostic(bad)

    def test_run_capacity_aware_evolving_diagnostic_rejects_non_state(self):
        for bad in (None, {}, [], "state"):
            with self.assertRaises(TypeError):
                run_capacity_aware_evolving_diagnostic(bad)

    def test_diagnostic_results_always_advisory_on_empty_state(self):
        state = self._empty_state()
        original_board = [row[:] for row in state.board]

        multi = run_multi_batch_diagnostic(state)
        self.assertFalse(multi.get("game_taps_enabled", True))
        self.assertFalse(multi.get("live_execution_allowed", True))
        self.assertFalse(multi.get("gameplay_actions_performed", True))
        self.assertFalse(multi.get("evidence_verified", True))
        self.assertEqual(state.board, original_board)

        evolving = run_evolving_board_diagnostic(state)
        self.assertFalse(evolving.get("game_taps_enabled", True))
        self.assertFalse(evolving.get("live_execution_allowed", True))
        self.assertFalse(evolving.get("gameplay_actions_performed", True))
        self.assertEqual(state.board, original_board)

        capacity = run_capacity_aware_evolving_diagnostic(state)
        self.assertFalse(capacity.get("game_taps_enabled", True))
        self.assertFalse(capacity.get("live_execution_allowed", True))
        self.assertFalse(capacity.get("gameplay_actions_performed", True))
        self.assertEqual(state.board, original_board)

    def test_run_orchestration_rejects_bad_path_types(self):
        for bad in (1, [], {}, True):
            with self.assertRaises(TypeError):
                run_orchestration(data_dir=bad)
            with self.assertRaises(TypeError):
                run_orchestration(candidate_report_path=bad)
            with self.assertRaises(TypeError):
                run_orchestration(observation_path=bad)
            with self.assertRaises(TypeError):
                run_orchestration(shooter_path=bad)


if __name__ == "__main__":
    unittest.main()

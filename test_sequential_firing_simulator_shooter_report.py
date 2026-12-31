import copy
import unittest

from sequential_firing_simulator import simulate_shooter, simulate_shooter_report


def _board():
    return [
        ["red", "blue", None],
        [None, "red", "green"],
        ["blue", None, "red"],
    ]


def _shooter(direction="top_down", lane=0, colour="red", ammo=2):
    return {"direction": direction, "lane": lane, "colour": colour, "ammo": ammo}


class SimulateShooterReportTests(unittest.TestCase):
    def test_valid_synthetic_shooter_succeeds(self):
        board = _board()
        original = copy.deepcopy(board)
        report = simulate_shooter_report(board, _shooter(), 1)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["shooter_index"], 1)
        self.assertIn("status", report["result"])
        self.assertGreaterEqual(report["result"]["shots_used"], 0)
        self.assertEqual(board, original)  # no mutation of caller board
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_list_board(self):
        report = simulate_shooter_report("not-a-board", _shooter(), 1)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("list of rows", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_non_dict_shooter(self):
        report = simulate_shooter_report(_board(), "not-dict", 1)
        self.assertFalse(report["ok"])
        self.assertIn("dictionary", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_bad_direction(self):
        report = simulate_shooter_report(_board(), _shooter(direction="diagonal"), 1)
        self.assertFalse(report["ok"])
        self.assertIn("Unsupported direction", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_negative_ammo(self):
        report = simulate_shooter_report(_board(), _shooter(ammo=-1), 1)
        self.assertFalse(report["ok"])
        self.assertIn("non-negative", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_lane_out_of_range(self):
        report = simulate_shooter_report(_board(), _shooter(lane=99), 1)
        self.assertFalse(report["ok"])
        self.assertIn("Lane must be between", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_bool_ammo_rejected(self):
        shooter = _shooter()
        shooter["ammo"] = True
        report = simulate_shooter_report(_board(), shooter, 1)
        self.assertFalse(report["ok"])
        self.assertIn("integer", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_empty_board_rejected(self):
        report = simulate_shooter_report([], _shooter(), 1)
        self.assertFalse(report["ok"])
        self.assertIn("non-empty", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_present_on_success_and_error(self):
        ok_report = simulate_shooter_report(_board(), _shooter(), 1)
        err_report = simulate_shooter_report(None, _shooter(), 1)
        for r in (ok_report, err_report):
            self.assertIn("game_taps_enabled", r)
            self.assertIn("live_execution_allowed", r)
            self.assertIn("gameplay_verified", r)
            self.assertFalse(r["game_taps_enabled"])
            self.assertFalse(r["live_execution_allowed"])
            self.assertFalse(r["gameplay_verified"])

    def test_underlying_contract_preserved(self):
        board = _board()
        direct = simulate_shooter(copy.deepcopy(board), _shooter(), 1)
        report = simulate_shooter_report(board, _shooter(), 1)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["status"], direct["status"])
        self.assertEqual(report["result"]["shots_used"], direct["shots_used"])
        self.assertEqual(report["result"]["removed_count"], direct["removed_count"])

    def test_no_input_mutation_on_error(self):
        board = _board()
        original = copy.deepcopy(board)
        shooter = _shooter(ammo=-1)
        original_shooter = copy.deepcopy(shooter)
        report = simulate_shooter_report(board, shooter, 1)
        self.assertFalse(report["ok"])
        self.assertEqual(board, original)
        self.assertEqual(shooter, original_shooter)


if __name__ == "__main__":
    unittest.main()

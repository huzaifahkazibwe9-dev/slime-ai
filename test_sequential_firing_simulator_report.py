import unittest
from sequential_firing_simulator import simulate_sequence, simulate_sequence_report


def _board():
    return [
        ["red", "blue", None],
        [None, "red", "green"],
        ["blue", None, "red"],
    ]


def _shooter(direction="top_down", lane=0, colour="red", ammo=2):
    return {"direction": direction, "lane": lane, "colour": colour, "ammo": ammo}


class SimulateSequenceReportTests(unittest.TestCase):
    def test_valid_synthetic_sequence_succeeds(self):
        board = _board()
        shooters = [_shooter()]
        report = simulate_sequence_report(board, shooters)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("results", report["result"])
        self.assertEqual(report["result"]["shooters_simulated"], 1)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_list_board(self):
        report = simulate_sequence_report("not-a-board", [_shooter()])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("list of rows", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_non_list_shooters(self):
        report = simulate_sequence_report(_board(), "not-a-list")
        self.assertFalse(report["ok"])
        self.assertIn("list of shooter", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_non_dict_shooter(self):
        report = simulate_sequence_report(_board(), ["not-dict"])
        self.assertFalse(report["ok"])
        self.assertIn("dictionary", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_bad_direction(self):
        report = simulate_sequence_report(_board(), [_shooter(direction="diagonal")])
        self.assertFalse(report["ok"])
        self.assertIn("Unsupported direction", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_negative_ammo(self):
        report = simulate_sequence_report(_board(), [_shooter(ammo=-1)])
        self.assertFalse(report["ok"])
        self.assertIn("non-negative", report["error"].lower() or "negative")
        self.assertFalse(report["game_taps_enabled"])

    def test_empty_shooters_succeeds(self):
        report = simulate_sequence_report(_board(), [])
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["shooters_simulated"], 0)
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_present_on_success_and_error(self):
        ok_report = simulate_sequence_report(_board(), [_shooter()])
        err_report = simulate_sequence_report(None, [])
        for r in (ok_report, err_report):
            self.assertIn("game_taps_enabled", r)
            self.assertIn("live_execution_allowed", r)
            self.assertIn("gameplay_verified", r)
            self.assertFalse(r["game_taps_enabled"])
            self.assertFalse(r["live_execution_allowed"])
            self.assertFalse(r["gameplay_verified"])

    def test_no_input_mutation_on_error(self):
        board = _board()
        original_board = [row[:] for row in board]
        shooters = [_shooter()]
        original_shooters = [dict(s) for s in shooters]
        simulate_sequence_report("bad", shooters)
        self.assertEqual(board, original_board)
        self.assertEqual(shooters, original_shooters)
        simulate_sequence_report(board, None)
        self.assertEqual(board, original_board)
        self.assertEqual(shooters, original_shooters)


if __name__ == "__main__":
    unittest.main()

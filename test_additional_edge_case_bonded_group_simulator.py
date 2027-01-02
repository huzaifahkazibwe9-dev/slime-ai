import unittest
from copy import deepcopy

from game_state import GameState, Shooter
from bonded_group_simulator import simulate_bonded_group


class BondedGroupSimulatorEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        a = Shooter("A", "red", 2, "right", accessible=True, bonded_ids=["B"])
        b = Shooter("B", "red", 2, "right", accessible=True, bonded_ids=["A"])
        self.state = GameState(
            board=[["red", "blue"], ["red", "red"]],
            shooters={"A": a, "B": b},
            conveyor=[],
            storage=[],
            level=1,
        )

    def test_non_gamestate_raises_typeerror(self):
        with self.assertRaises(TypeError):
            simulate_bonded_group("not-a-state", "A")
        with self.assertRaises(TypeError):
            simulate_bonded_group(None, "A")
        with self.assertRaises(TypeError):
            simulate_bonded_group({}, "A")

    def test_bad_shooter_id_raises_typeerror(self):
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, True)
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, "")
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, "   ")
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, None)
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, 42)

    def test_invalid_gamestate_content_raises_valueerror(self):
        bad = GameState(board=[], shooters={})
        with self.assertRaises(ValueError):
            simulate_bonded_group(bad, "A")

        # Rugged board
        rugged = GameState(board=[["red"], ["blue", "green"]], shooters={"A": Shooter("A", "red", 1)})
        with self.assertRaises(ValueError):
            simulate_bonded_group(rugged, "A")

    def test_unknown_shooter_raises_valueerror(self):
        with self.assertRaises(ValueError) as cm:
            simulate_bonded_group(self.state, "UNKNOWN")
        self.assertIn("Unknown shooter", str(cm.exception))

    def test_incomplete_bonded_group_raises_valueerror(self):
        solo = Shooter("S", "red", 1, accessible=True, bonded_ids=["MISSING"])
        state = GameState(board=[["red"]], shooters={"S": solo})
        with self.assertRaises(ValueError) as cm:
            simulate_bonded_group(state, "S")
        self.assertIn("bonded", str(cm.exception).lower())

    def test_non_bool_consume_state_raises_typeerror(self):
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, "A", consume_state="yes")
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, "A", consume_state=1)
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, "A", consume_state=None)

    def test_not_selectable_returns_advisory_report_without_verification_claims(self):
        # Fill conveyor to capacity so group cannot be selected
        extras = {f"X{i}": Shooter(f"X{i}", "blue", 1, accessible=False) for i in range(1, 6)}
        full = GameState(
            board=[["red"]],
            shooters={
                "A": Shooter("A", "red", 1, accessible=True, bonded_ids=["B"]),
                "B": Shooter("B", "red", 1, accessible=True, bonded_ids=["A"]),
                **extras,
            },
            conveyor=["X1", "X2", "X3", "X4", "X5"],
        )
        original = deepcopy(full)
        report = simulate_bonded_group(full, "A")
        self.assertEqual(report["status"], "GROUP_NOT_SELECTABLE")
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        # Source unchanged
        self.assertEqual(full.board, original.board)
        self.assertEqual(full.conveyor, original.conveyor)

    def test_valid_synthetic_leaves_source_unmutated_and_no_verification_claims(self):
        original = deepcopy(self.state)
        report = simulate_bonded_group(self.state, "A", consume_state=False)
        self.assertEqual(report["status"], "SIMULATED")
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["source_state_unchanged"])
        # Source state itself is unmutated
        self.assertEqual(self.state.board, original.board)
        self.assertEqual(self.state.conveyor, original.conveyor)
        self.assertEqual(
            {k: v.ammo for k, v in self.state.shooters.items()},
            {k: v.ammo for k, v in original.shooters.items()},
        )
        self.assertEqual(
            {k: list(v.bonded_ids) for k, v in self.state.shooters.items()},
            {k: list(v.bonded_ids) for k, v in original.shooters.items()},
        )


if __name__ == "__main__":
    unittest.main()

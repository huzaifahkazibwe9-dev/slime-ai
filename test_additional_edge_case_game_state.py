import unittest
from copy import deepcopy

from game_state import GameState, Shooter, LifeState, CONVEYOR_LIMIT, STORAGE_LIMIT


class GameStateEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", None, "blue"],
            [None, "green", None],
            ["blue", "red", None],
        ]
        self.shooters = {
            "S1": Shooter("S1", "red", 5, direction="right", x=0, y=0, accessible=True),
            "S2": Shooter("S2", "blue", 3, direction="up", x=1, y=1, accessible=True),
        }
        self.state = GameState(
            board=self.board,
            shooters=self.shooters,
            conveyor=[],
            storage=[],
            level=1,
        )

    def test_select_group_unknown_shooter_returns_false_without_mutation(self):
        original = deepcopy(self.state)
        result = self.state.select_group("missing")
        self.assertFalse(result)
        self.assertEqual(self.state.conveyor, original.conveyor)
        self.assertEqual(self.state.storage, original.storage)
        self.assertTrue(self.state.shooters["S1"].accessible)

    def test_select_group_inaccessible_returns_false_without_mutation(self):
        self.state.shooters["S1"].accessible = False
        original_conveyor = list(self.state.conveyor)
        result = self.state.select_group("S1")
        self.assertFalse(result)
        self.assertEqual(self.state.conveyor, original_conveyor)

    def test_select_group_when_conveyor_full_returns_false(self):
        self.state.conveyor = ["dummy"] * CONVEYOR_LIMIT
        result = self.state.select_group("S1")
        self.assertFalse(result)
        self.assertEqual(len(self.state.conveyor), CONVEYOR_LIMIT)

    def test_transfer_from_storage_unknown_or_not_in_storage_returns_false(self):
        result = self.state.transfer_from_storage("missing")
        self.assertFalse(result)
        self.state.storage = ["S1"]
        result = self.state.transfer_from_storage("S2")
        self.assertFalse(result)
        self.assertEqual(self.state.storage, ["S1"])
        self.assertEqual(self.state.conveyor, [])

    def test_transfer_from_storage_when_conveyor_full_returns_false(self):
        self.state.storage = ["S1"]
        self.state.conveyor = ["dummy"] * CONVEYOR_LIMIT
        result = self.state.transfer_from_storage("S1")
        self.assertFalse(result)
        self.assertIn("S1", self.state.storage)
        self.assertEqual(len(self.state.conveyor), CONVEYOR_LIMIT)

    def test_validate_rejects_empty_board(self):
        state = GameState(board=[], shooters={})
        errors = state.validate()
        self.assertIn("Board is empty", errors)

    def test_validate_rejects_ragged_board(self):
        state = GameState(board=[["red"], ["blue", "green"]], shooters={})
        errors = state.validate()
        self.assertTrue(any("different widths" in e for e in errors))

    def test_validate_rejects_invalid_board_colour_labels(self):
        state = GameState(board=[["red", 123, None]], shooters={})
        errors = state.validate()
        self.assertTrue(any("Invalid board colour label" in e for e in errors))

    def test_validate_rejects_asymmetric_bonds(self):
        s1 = Shooter("S1", "red", 1, bonded_ids=["S2"])
        s2 = Shooter("S2", "blue", 1, bonded_ids=[])  # missing reciprocal
        state = GameState(board=[["red"]], shooters={"S1": s1, "S2": s2})
        errors = state.validate()
        self.assertTrue(any("Asymmetric bond" in e for e in errors))

    def test_validate_rejects_oversized_bonded_group(self):
        # Create a chain of 4
        shooters = {
            f"S{i}": Shooter(f"S{i}", "red", 1, bonded_ids=[f"S{i-1}", f"S{i+1}"] if 1 < i < 4 else [f"S{2}"] if i == 1 else [f"S{3}"])
            for i in range(1, 5)
        }
        # Fix bonds properly
        shooters["S1"].bonded_ids = ["S2"]
        shooters["S2"].bonded_ids = ["S1", "S3"]
        shooters["S3"].bonded_ids = ["S2", "S4"]
        shooters["S4"].bonded_ids = ["S3"]
        state = GameState(board=[["red"]], shooters=shooters)
        errors = state.validate()
        self.assertTrue(any("exceeds maximum size of 3" in e for e in errors))

    def test_can_add_to_conveyor_rejects_non_positive(self):
        self.assertFalse(self.state.can_add_to_conveyor(0))
        self.assertFalse(self.state.can_add_to_conveyor(-1))
        self.assertTrue(self.state.can_add_to_conveyor(1))

    def test_life_state_non_finite_timestamp_leaves_state_unchanged(self):
        life = LifeState(lives=1, last_regeneration=0.0)
        original_lives = life.lives
        original_last = life.last_regeneration
        life.update(now=float("nan"))
        self.assertEqual(life.lives, original_lives)
        self.assertEqual(life.last_regeneration, original_last)
        life.update(now=float("inf"))
        self.assertEqual(life.lives, original_lives)

    def test_valid_select_group_mutates_as_expected_and_disables_accessible(self):
        result = self.state.select_group("S1")
        self.assertTrue(result)
        self.assertIn("S1", self.state.conveyor)
        self.assertFalse(self.state.shooters["S1"].accessible)
        # No gameplay verification flags exist on GameState; operation is pure advisory simulation.

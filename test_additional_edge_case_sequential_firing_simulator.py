"""Additional edge-case regressions for sequential_firing_simulator.

Fail-closed TypeError/ValueError on malformed boards and shooters.
Pure synthetic valid path leaves inputs unmutated and sets
gameplay_actions_performed=False. No private fixtures. No gameplay taps.
"""

import copy
import unittest

from sequential_firing_simulator import (
    simulate_sequence,
    simulate_shooter,
    validate_board,
    validate_shooter,
)


def _valid_board():
    return [
        ["cyan", "white", None],
        [None, "cyan", "red"],
        ["white", None, "cyan"],
    ]


def _valid_shooter(**overrides):
    shooter = {
        "direction": "top_down",
        "lane": 0,
        "colour": "cyan",
        "ammo": 2,
    }
    shooter.update(overrides)
    return shooter


class SequentialFiringSimulatorAdditionalEdgeCaseTests(unittest.TestCase):
    def test_validate_board_rejects_non_list_empty_ragged_and_bad_cells(self):
        with self.assertRaises(TypeError):
            validate_board(None)
        with self.assertRaises(TypeError):
            validate_board("not-a-board")
        with self.assertRaises(TypeError):
            validate_board({"board": []})
        with self.assertRaises(ValueError):
            validate_board([])
        with self.assertRaises(TypeError):
            validate_board([["cyan"], "not-a-row"])
        with self.assertRaises(ValueError):
            validate_board([[]])
        with self.assertRaises(ValueError):
            validate_board([["cyan", "white"], ["cyan"]])  # ragged

        board = _valid_board()
        board[0][0] = True
        with self.assertRaises(TypeError):
            validate_board(board)

        board = _valid_board()
        board[1][1] = 42
        with self.assertRaises(TypeError):
            validate_board(board)

        board = _valid_board()
        board[2][2] = ""
        with self.assertRaises(ValueError):
            validate_board(board)

        board = _valid_board()
        board[0][1] = "   "
        with self.assertRaises(ValueError):
            validate_board(board)

    def test_validate_shooter_rejects_malformed_fields(self):
        with self.assertRaises(TypeError):
            validate_shooter(None)
        with self.assertRaises(TypeError):
            validate_shooter(["top_down", 0, "cyan", 1])
        with self.assertRaises(ValueError):
            validate_shooter({})  # missing required
        with self.assertRaises(ValueError):
            validate_shooter({"direction": "top_down", "lane": 0, "colour": "cyan"})  # missing ammo

        with self.assertRaises(TypeError):
            validate_shooter(_valid_shooter(direction=True))
        with self.assertRaises(TypeError):
            validate_shooter(_valid_shooter(direction=123))
        with self.assertRaises(ValueError):
            validate_shooter(_valid_shooter(direction="diagonal"))
        with self.assertRaises(ValueError):
            validate_shooter(_valid_shooter(direction=""))

        with self.assertRaises(TypeError):
            validate_shooter(_valid_shooter(lane=True))  # bool is not int
        with self.assertRaises(TypeError):
            validate_shooter(_valid_shooter(lane=1.5))
        with self.assertRaises(TypeError):
            validate_shooter(_valid_shooter(lane="0"))

        with self.assertRaises(TypeError):
            validate_shooter(_valid_shooter(colour=None))
        with self.assertRaises(TypeError):
            validate_shooter(_valid_shooter(colour=42))
        with self.assertRaises(ValueError):
            validate_shooter(_valid_shooter(colour=""))
        with self.assertRaises(ValueError):
            validate_shooter(_valid_shooter(colour="   "))

        with self.assertRaises(TypeError):
            validate_shooter(_valid_shooter(ammo=True))
        with self.assertRaises(TypeError):
            validate_shooter(_valid_shooter(ammo=1.0))
        with self.assertRaises(ValueError):
            validate_shooter(_valid_shooter(ammo=-1))

    def test_simulate_shooter_and_sequence_reject_malformed_inputs(self):
        board = _valid_board()
        shooter = _valid_shooter()

        with self.assertRaises(TypeError):
            simulate_shooter(None, shooter, 1)
        with self.assertRaises(TypeError):
            simulate_shooter(board, None, 1)
        with self.assertRaises(TypeError):
            simulate_sequence(None, [shooter])
        with self.assertRaises(TypeError):
            simulate_sequence(board, None)
        with self.assertRaises(TypeError):
            simulate_sequence(board, [None])

        # Invalid shooter content still fails closed
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(board, [_valid_shooter(direction="bad")])
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(board, [_valid_shooter(ammo=-5)])

    def test_valid_synthetic_path_leaves_inputs_unmutated_and_advisory(self):
        board = _valid_board()
        original_board = copy.deepcopy(board)
        shooters = [
            _valid_shooter(direction="top_down", lane=0, colour="cyan", ammo=2),
            _valid_shooter(direction="left_right", lane=1, colour="white", ammo=1),
        ]
        original_shooters = copy.deepcopy(shooters)

        result = simulate_sequence(board, shooters)

        self.assertEqual(board, original_board)
        self.assertEqual(shooters, original_shooters)
        self.assertIsInstance(result, dict)
        self.assertGreaterEqual(result["shooters_simulated"], 0)
        self.assertFalse(result["gameplay_actions_performed"])
        self.assertTrue(result["original_board_unchanged"])
        # No live-execution or verification claims on pure synthetic result.
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("live_execution_allowed", True))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Additional edge-case regressions for board_loader.load_board.

Fail-closed TypeError/ValueError on malformed path types, grid_size, board,
occupancy mask, colours, and confidence report before or during pure in-memory
validation. Pure synthetic valid path leaves source files unmutated and
returns advisory flags (game_taps_enabled=False, verified=False,
tile_removals_verified=False, board_transition_verified=False).
GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

import main
from board_loader import load_board


def _minimal_valid_fixtures():
    """Return (vision_dict, confidence_dict) for a 2x2 pure synthetic board."""
    board = [["cyan", "red"], ["blue", "cyan"]]
    vision = {
        "grid_size": [2, 2],
        "board": board,
        "occupancy": {
            "mask": [[1, 1], [1, 1]],
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
        },
    }
    confidence = {
        "grid_size": [2, 2],
        "all_cells_preserved": True,
        "cells": [
            [
                {"row": 0, "column": 0, "colour": "cyan",
                 "confidence": "requires_confirmation", "is_boundary": True},
                {"row": 0, "column": 1, "colour": "red",
                 "confidence": "requires_confirmation", "is_boundary": True},
            ],
            [
                {"row": 1, "column": 0, "colour": "blue",
                 "confidence": "requires_confirmation", "is_boundary": True},
                {"row": 1, "column": 1, "colour": "cyan",
                 "confidence": "requires_confirmation", "is_boundary": True},
            ],
        ],
    }
    return vision, confidence, board


class BoardLoaderAdditionalEdgeCases(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.vision, self.confidence, self.board = _minimal_valid_fixtures()
        self.vision_path = self.root / "vision.json"
        self.confidence_path = self.root / "confidence.json"
        self.vision_path.write_text(json.dumps(self.vision))
        self.confidence_path.write_text(json.dumps(self.confidence))
        self.original_vision_text = self.vision_path.read_text()
        self.original_confidence_text = self.confidence_path.read_text()

    def tearDown(self):
        self.temp.cleanup()

    def test_rejects_non_path_types(self):
        for bad in (None, 1, 1.5, True, False, [], {}, object()):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    load_board(bad, self.confidence_path)
                with self.assertRaises(TypeError):
                    load_board(self.vision_path, bad)

    def test_rejects_bad_grid_size(self):
        cases = [
            {"grid_size": None},
            {"grid_size": "2x2"},
            {"grid_size": [2]},
            {"grid_size": [2, 2, 2]},
            {"grid_size": [True, 2]},
            {"grid_size": [2, False]},
            {"grid_size": [0, 2]},
            {"grid_size": [2, -1]},
            {"grid_size": [1.5, 2]},
        ]
        for override in cases:
            data = copy.deepcopy(self.vision)
            data.update(override)
            path = self.root / "bad_grid.json"
            path.write_text(json.dumps(data))
            with self.subTest(override=override):
                with self.assertRaises((TypeError, ValueError)):
                    load_board(path, self.confidence_path)

    def test_rejects_bad_board_structure(self):
        cases = [
            {"board": None},
            {"board": "not a list"},
            {"board": [["cyan", "red"]]},  # wrong height
            {"board": [["cyan"], ["blue", "cyan"]]},  # non-rect / wrong width
            {"board": [[None, "red"], ["blue", "cyan"]]},
            {"board": [[True, "red"], ["blue", "cyan"]]},
            {"board": [[1, "red"], ["blue", "cyan"]]},
            {"board": [["", "red"], ["blue", "cyan"]]},
            {"board": [["  ", "red"], ["blue", "cyan"]]},
            {"board": [["cyan", "red"], "not a list"]},
        ]
        for override in cases:
            data = copy.deepcopy(self.vision)
            data.update(override)
            path = self.root / "bad_board.json"
            path.write_text(json.dumps(data))
            with self.subTest(override=override):
                with self.assertRaises((TypeError, ValueError)):
                    load_board(path, self.confidence_path)

    def test_rejects_bad_occupancy_mask(self):
        cases = [
            {"occupancy": None},
            {"occupancy": "not dict"},
            {"occupancy": {"mask": None}},
            {"occupancy": {"mask": [[1, 1]]}},  # wrong height
            {"occupancy": {"mask": [[1], [1, 1]]}},  # non-rect
            {"occupancy": {"mask": [[1, 0], [1, 1]]}},  # not all occupied
            {"occupancy": {"mask": [[1, True], [1, 1]]}},
            {"occupancy": {"mask": [[1, 2], [1, 1]]}},
            {"occupancy": {"mask": [[1, 1], "not list"]}},
        ]
        for override in cases:
            data = copy.deepcopy(self.vision)
            data.update(override)
            path = self.root / "bad_mask.json"
            path.write_text(json.dumps(data))
            with self.subTest(override=override):
                with self.assertRaises((TypeError, ValueError)):
                    load_board(path, self.confidence_path)

    def test_rejects_bad_confidence_report(self):
        # non-dict
        path = self.root / "bad_conf.json"
        path.write_text(json.dumps([1, 2, 3]))
        with self.assertRaises(TypeError):
            load_board(self.vision_path, path)

        # mismatched grid_size
        conf = copy.deepcopy(self.confidence)
        conf["grid_size"] = [3, 2]
        path.write_text(json.dumps(conf))
        with self.assertRaises(ValueError):
            load_board(self.vision_path, path)

        # missing / bad cells
        conf = copy.deepcopy(self.confidence)
        conf["cells"] = None
        path.write_text(json.dumps(conf))
        with self.assertRaises(TypeError):
            load_board(self.vision_path, path)

        conf = copy.deepcopy(self.confidence)
        conf["cells"] = conf["cells"][:1]  # wrong height
        path.write_text(json.dumps(conf))
        with self.assertRaises(ValueError):
            load_board(self.vision_path, path)

        # all_cells_preserved not True
        conf = copy.deepcopy(self.confidence)
        conf["all_cells_preserved"] = False
        path.write_text(json.dumps(conf))
        with self.assertRaises(ValueError):
            load_board(self.vision_path, path)

        conf = copy.deepcopy(self.confidence)
        conf["all_cells_preserved"] = None
        path.write_text(json.dumps(conf))
        with self.assertRaises(ValueError):
            load_board(self.vision_path, path)

    def test_valid_synthetic_path_advisory_only_and_unmutated(self):
        result = load_board(self.vision_path, self.confidence_path)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["width"], 2)
        self.assertEqual(result["height"], 2)
        self.assertEqual(result["board"], self.board)
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["board_transition_verified"])
        self.assertFalse(result["colour_classification_verified"])
        self.assertFalse(result["initial_occupancy_user_confirmed"])
        self.assertTrue(result["confidence_available"])
        # source files not mutated
        self.assertEqual(self.vision_path.read_text(), self.original_vision_text)
        self.assertEqual(self.confidence_path.read_text(), self.original_confidence_text)
        # global safety flag remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

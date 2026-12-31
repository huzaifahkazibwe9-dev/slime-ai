#!/usr/bin/env python3
"""Unit tests for board_loader.load_board_report.

Non-breaking advisory wrapper. Surfaces TypeError/ValueError as ok=False.
Synthetic offline fixtures only. No private evidence. GAME_TAPS_ENABLED remains False.
"""

import json
import tempfile
import unittest
from pathlib import Path

from board_loader import load_board, load_board_report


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
    return vision, confidence


class TestLoadBoardReport(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.vision_path = Path(self.tmpdir.name) / "vision.json"
        self.confidence_path = Path(self.tmpdir.name) / "confidence.json"
        vision, confidence = _minimal_valid_fixtures()
        self.vision_path.write_text(json.dumps(vision))
        self.confidence_path.write_text(json.dumps(confidence))

    def test_valid_synthetic_success(self):
        report = load_board_report(self.vision_path, self.confidence_path)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["width"], 2)
        self.assertEqual(report["result"]["height"], 2)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Underlying also carries the flags
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])

    def test_bad_path_type_error(self):
        report = load_board_report(123, self.confidence_path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("path must be a string or Path", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_bad_confidence_path_type_error(self):
        report = load_board_report(self.vision_path, None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("confidence_path must be a string or Path", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_invalid_grid_size_value_error(self):
        vision, confidence = _minimal_valid_fixtures()
        vision["grid_size"] = [0, 2]
        self.vision_path.write_text(json.dumps(vision))
        report = load_board_report(self.vision_path, self.confidence_path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Invalid board grid dimensions", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_malformed_board_type_error(self):
        vision, confidence = _minimal_valid_fixtures()
        vision["board"] = "not a list"
        self.vision_path.write_text(json.dumps(vision))
        report = load_board_report(self.vision_path, self.confidence_path)
        self.assertFalse(report["ok"])
        self.assertIn("board must be a list of rows", report["error"])

    def test_underlying_contract_unchanged(self):
        direct = load_board(self.vision_path, self.confidence_path)
        report = load_board_report(self.vision_path, self.confidence_path)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_flags_present_on_error(self):
        report = load_board_report("nonexistent.json", self.confidence_path)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertIsNone(report["result"])


if __name__ == "__main__":
    unittest.main()

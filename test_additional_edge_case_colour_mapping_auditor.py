#!/usr/bin/env python3
"""Additional edge-case regressions for colour_mapping_auditor.audit.

Fail-closed TypeError/ValueError on malformed board_data, shooter_data,
and mapping_data structures (missing keys, wrong types, non-dict shooters,
bad color dicts, whitespace IDs/names, non-list visible_shooters).
Pure synthetic valid path leaves inputs unmutated with
gameplay_verified=False, live_execution_allowed=False, game_taps_enabled=False, gameplay_taps_enabled=False.
GAME_TAPS_ENABLED remains False. Offline/advisory only.
"""

import copy
import unittest

from colour_mapping_auditor import audit


def _minimal_valid():
    board = {
        "grid_size": [1, 1],
        "board": [["white"]],
        "raw_rgb": [[[255, 255, 255]]],
    }
    shooters = {
        "visible_shooters": [
            {
                "id": "s1",
                "color": {"name": "white", "rgb": [250, 250, 250]},
            }
        ]
    }
    mappings = {"mappings": {}}
    return board, shooters, mappings


class ColourMappingAuditorAdditionalEdgeCases(unittest.TestCase):
    def test_missing_board_keys_raises(self):
        board, shooters, mappings = _minimal_valid()
        for bad in ({}, {"board": []}, {"raw_rgb": []}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    audit(bad, shooters, mappings)

    def test_visible_shooters_not_list_raises(self):
        board, _, mappings = _minimal_valid()
        for bad in (None, {}, "list", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    audit(board, {"visible_shooters": bad}, mappings)

    def test_shooter_not_dict_raises(self):
        board, _, mappings = _minimal_valid()
        for bad in (None, [], "shooter", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    audit(board, {"visible_shooters": [bad]}, mappings)

    def test_bad_shooter_id_raises(self):
        board, _, mappings = _minimal_valid()
        for bad_id in (None, 1, True, "", "   ", []):
            with self.subTest(bad_id=bad_id):
                shooter = {"id": bad_id, "color": {"name": "white", "rgb": [1, 2, 3]}}
                with self.assertRaises(ValueError):
                    audit(board, {"visible_shooters": [shooter]}, mappings)

    def test_bad_color_dict_raises(self):
        board, _, mappings = _minimal_valid()
        base = {"id": "s1"}
        for bad_color in (None, [], "color", 1, True):
            with self.subTest(bad_color=bad_color):
                shooter = {**base, "color": bad_color}
                with self.assertRaises(TypeError):
                    audit(board, {"visible_shooters": [shooter]}, mappings)

    def test_bad_color_name_raises(self):
        board, _, mappings = _minimal_valid()
        for bad_name in (None, 1, True, "", "   ", []):
            with self.subTest(bad_name=bad_name):
                shooter = {
                    "id": "s1",
                    "color": {"name": bad_name, "rgb": [1, 2, 3]},
                }
                with self.assertRaises(ValueError):
                    audit(board, {"visible_shooters": [shooter]}, mappings)

    def test_missing_rgb_raises(self):
        board, _, mappings = _minimal_valid()
        shooter = {"id": "s1", "color": {"name": "white"}}
        with self.assertRaises(ValueError):
            audit(board, {"visible_shooters": [shooter]}, mappings)

    def test_mappings_not_dict_raises(self):
        board, shooters, _ = _minimal_valid()
        for bad in (None, [], "map", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    audit(board, shooters, {"mappings": bad})

    def test_valid_synthetic_path_unmutated_and_advisory(self):
        board, shooters, mappings = _minimal_valid()
        board_copy = copy.deepcopy(board)
        shooters_copy = copy.deepcopy(shooters)
        mappings_copy = copy.deepcopy(mappings)

        result = audit(board, shooters, mappings)

        self.assertEqual(board, board_copy)
        self.assertEqual(shooters, shooters_copy)
        self.assertEqual(mappings, mappings_copy)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["gameplay_taps_enabled"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertEqual(len(result["results"]), 1)
        self.assertFalse(result["results"][0]["verified"])
        self.assertEqual(result["results"][0]["best_candidate"], "white")

        # Confirm module-level safety flag remains false
        import colour_mapping_auditor
        self.assertFalse(getattr(colour_mapping_auditor, "GAME_TAPS_ENABLED", False))


if __name__ == "__main__":
    unittest.main()

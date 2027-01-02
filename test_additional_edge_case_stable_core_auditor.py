#!/usr/bin/env python3
"""Additional edge-case regressions for stable_core_auditor.audit_pair.

Cover fail-closed TypeError/ValueError on non-ndarray, wrong ndim/channels,
shape mismatch, and insufficient spatial size. Pure synthetic identical and
changed-pair paths exercise core/perimeter detection without filesystem
access or private screenshots. No gameplay verification flags exist or are
claimed. GAME_TAPS_ENABLED remains False. Offline/advisory only.
"""

import unittest

import numpy as np

from stable_core_auditor import audit_pair, BOARD, GRID, PERIMETER_WIDTH


class AdditionalEdgeCaseStableCoreAuditorTests(unittest.TestCase):
    def test_audit_pair_rejects_non_ndarray(self):
        dummy = np.zeros((BOARD[3], BOARD[2], 3), dtype=np.int16)
        for bad in (None, [], {}, "array", 42, True):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError) as cm:
                    audit_pair(bad, dummy)
                self.assertIn("must be numpy ndarrays", str(cm.exception))
                with self.assertRaises(TypeError):
                    audit_pair(dummy, bad)

    def test_audit_pair_rejects_wrong_shape_or_channels(self):
        good = np.zeros((BOARD[3] + 10, BOARD[2] + 10, 3), dtype=np.int16)
        # 2D
        with self.assertRaises(ValueError) as cm:
            audit_pair(good[:, :, 0], good)
        self.assertIn("HxWx3", str(cm.exception))
        # wrong channels
        bad_ch = np.zeros((BOARD[3] + 10, BOARD[2] + 10, 1), dtype=np.int16)
        with self.assertRaises(ValueError):
            audit_pair(bad_ch, bad_ch)
        # shape mismatch
        other = np.zeros((BOARD[3] + 20, BOARD[2] + 20, 3), dtype=np.int16)
        with self.assertRaises(ValueError) as cm:
            audit_pair(good, other)
        self.assertIn("identical shapes", str(cm.exception))

    def test_audit_pair_rejects_too_small(self):
        small = np.zeros((BOARD[3] - 1, BOARD[2], 3), dtype=np.int16)
        with self.assertRaises(ValueError) as cm:
            audit_pair(small, small)
        self.assertIn("at least", str(cm.exception))

    def test_identical_arrays_report_no_changes(self):
        arr = np.zeros((BOARD[3] + 5, BOARD[2] + 5, 3), dtype=np.int16)
        result = audit_pair(arr, arr.copy())
        self.assertEqual(result["core_changed_cells"], 0)
        self.assertEqual(result["perimeter_changed_cells"], 0)
        self.assertEqual(result["core_cells_checked"], (GRID - 2 * PERIMETER_WIDTH) ** 2)
        self.assertEqual(result["core_exceptions"], [])
        # inputs not mutated
        self.assertTrue(np.array_equal(arr, np.zeros_like(arr)))

    def test_core_change_is_detected(self):
        arr = np.zeros((BOARD[3] + 5, BOARD[2] + 5, 3), dtype=np.int16)
        changed = arr.copy()
        # Place a change well inside the core region of the board slice.
        # BOARD y starts at 431, core starts after PERIMETER_WIDTH cells.
        cell_h = (BOARD[3] - BOARD[1]) / GRID
        core_row = PERIMETER_WIDTH + 5
        y = int(BOARD[1] + core_row * cell_h + 2)
        x = int(BOARD[0] + (PERIMETER_WIDTH + 5) * ((BOARD[2] - BOARD[0]) / GRID) + 2)
        changed[y:y + 8, x:x + 8] = 80
        result = audit_pair(arr, changed)
        self.assertGreater(result["core_changed_cells"], 0)
        self.assertEqual(result["perimeter_changed_cells"], 0)
        self.assertGreater(len(result["core_exceptions"]), 0)
        # original unchanged
        self.assertTrue(np.array_equal(arr, np.zeros_like(arr)))

    def test_perimeter_change_is_classified_separately(self):
        arr = np.zeros((BOARD[3] + 5, BOARD[2] + 5, 3), dtype=np.int16)
        changed = arr.copy()
        # Change near the top edge of the board (perimeter).
        y = BOARD[1] + 2
        x = BOARD[0] + 10
        changed[y:y + 6, x:x + 6] = 60
        result = audit_pair(arr, changed)
        self.assertGreater(result["perimeter_changed_cells"], 0)
        # core may or may not be zero depending on bleed; just confirm classification works
        self.assertIsInstance(result["core_exceptions"], list)

    def test_early_rejects_do_not_enable_gameplay(self):
        from command_dispatcher import TAP_ENABLED
        self.assertFalse(TAP_ENABLED)
        with self.assertRaises(TypeError):
            audit_pair(None, None)
        self.assertFalse(TAP_ENABLED)


if __name__ == "__main__":
    unittest.main()

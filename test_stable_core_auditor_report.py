#!/usr/bin/env python3
"""Unit tests for stable_core_auditor.audit_pair_report wrapper.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, and no mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

import numpy as np

from stable_core_auditor import audit_pair_report, BOARD, GRID


class StableCoreAuditorReportTests(unittest.TestCase):
    def setUp(self):
        # Minimal valid synthetic boards covering the required bounds
        h, w = BOARD[3] + 10, BOARD[2] + 10
        self.valid_a = np.zeros((h, w, 3), dtype=np.int16)
        self.valid_b = np.zeros((h, w, 3), dtype=np.int16)
        # Small difference in core area for non-empty result
        self.valid_b[BOARD[1] + 100, BOARD[0] + 100] = [10, 10, 10]

    def test_valid_synthetic_success(self):
        a = copy.deepcopy(self.valid_a)
        b = copy.deepcopy(self.valid_b)
        report = audit_pair_report(a, b)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("core_changed_cells", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # No mutation
        self.assertTrue(np.array_equal(a, self.valid_a))
        self.assertTrue(np.array_equal(b, self.valid_b))

    def test_type_error_non_ndarray(self):
        report = audit_pair_report("not an array", self.valid_b)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("numpy ndarrays", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_second_arg(self):
        report = audit_pair_report(self.valid_a, None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("numpy ndarrays", report["error"])

    def test_value_error_wrong_shape(self):
        bad = np.zeros((10, 10, 3), dtype=np.int16)
        report = audit_pair_report(bad, bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("at least", report["error"])

    def test_value_error_ndim(self):
        bad = np.zeros((BOARD[3] + 10, BOARD[2] + 10), dtype=np.int16)
        report = audit_pair_report(bad, bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("HxWx3", report["error"])

    def test_value_error_shape_mismatch(self):
        other = np.zeros((BOARD[3] + 20, BOARD[2] + 20, 3), dtype=np.int16)
        report = audit_pair_report(self.valid_a, other)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("identical shapes", report["error"])

    def test_flags_on_error(self):
        report = audit_pair_report([], [])
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_identical_arrays_success(self):
        a = copy.deepcopy(self.valid_a)
        report = audit_pair_report(a, a)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["core_changed_cells"], 0)
        self.assertFalse(report["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()

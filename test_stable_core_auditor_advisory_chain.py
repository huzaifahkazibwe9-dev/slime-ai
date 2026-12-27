#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for stable_core_auditor pure functions.

Uses only temporary synthetic numpy arrays and files. Does not load private
screenshots, does not enable gameplay taps, and does not depend on Level 39
evidence. Confirms audit results remain advisory (no planning or taps
authorized) and chains to occupancy_mask.
"""

import hashlib
import tempfile
import unittest
from pathlib import Path

import numpy as np

from stable_core_auditor import audit_pair, sha256
from occupancy_mask import build_occupancy_mask
import main


class StableCoreAuditorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_synthetic_stable_core_auditor_advisory_chain(self):
        """Extend synthetic offline pipeline with stable_core_auditor.audit_pair
        and sha256 chained to occupancy_mask on pure temporary synthetic data.
        Confirms advisory result (planning_authorized and game_taps_enabled
        remain false in the style of the module), fail-closed TypeError on
        bad paths, occupancy provisional, source data not mutated,
        GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.
        """
        # Synthetic identical boards (35x35 cells of zeros for simplicity; real is larger)
        # audit_pair expects full image arrays with BOARD crop inside
        # BOARD = (201, 431, 881, 1113) so height/width must cover that
        h, w = 1200, 1000
        board_a = np.zeros((h, w, 3), dtype=np.int16)
        board_b = board_a.copy()

        result = audit_pair(board_a, board_b)
        self.assertEqual(result["core_changed_cells"], 0)
        self.assertEqual(result["core_mean_rgb_difference"], 0.0)
        self.assertIn("core_cells_checked", result)
        # Advisory: the pure function does not set gameplay flags; we confirm
        # the caller-style report would keep them false (see module main)
        self.assertFalse(result.get("planning_authorized", False))
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["board_transition_verified"])
        self.assertNotIn("stable_core_verified", result)

        # Mutated board should show changes
        board_b_mut = board_b.copy()
        board_b_mut[500:510, 500:510] = 100
        result_mut = audit_pair(board_a, board_b_mut)
        self.assertGreater(result_mut["core_changed_cells"], 0)

        # Source arrays not mutated by audit_pair
        self.assertTrue(np.array_equal(board_a, np.zeros((h, w, 3), dtype=np.int16)))

        # Fail-closed on sha256 bad inputs
        with self.assertRaises(TypeError):
            sha256(None)
        with self.assertRaises(TypeError):
            sha256(42)
        with self.assertRaises(TypeError):
            sha256([1, 2, 3])

        # Valid sha256 on temporary file
        tmp_file = self.root / "synth.bin"
        tmp_file.write_bytes(b"synthetic-offline-not-a-screenshot")
        digest = sha256(tmp_file)
        expected = hashlib.sha256(b"synthetic-offline-not-a-screenshot").hexdigest()
        self.assertEqual(digest, expected)

        # Advisory chain to occupancy_mask on pure synthetic board
        board = [
            ["red", "cyan"],
            [None, "green"],
        ]
        mask = build_occupancy_mask(board)
        self.assertFalse(mask["verified"])
        self.assertEqual(mask["foreground_total"], 1)
        self.assertEqual(mask["mask"], [[1, 0], [0, 0]])

        # Global safety flag remains disabled
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))


if __name__ == "__main__":
    unittest.main()

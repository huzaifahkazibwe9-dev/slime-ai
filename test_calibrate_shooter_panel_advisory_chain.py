#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for calibrate_shooter_panel.create_preview.

Uses only temporary synthetic images. Does not enable gameplay taps
and does not depend on private Level 39 fixtures.
"""

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from calibrate_shooter_panel import create_preview
from occupancy_mask import build_occupancy_mask
import main


class CalibrateShooterPanelAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "source.png"
        Image.new("RGB", (400, 300), (120, 180, 60)).save(self.source)
        self.output = self.root / "preview.png"

    def tearDown(self):
        self.temp.cleanup()

    def test_synthetic_calibrate_preview_advisory_chain(self):
        """Extend synthetic offline pipeline with calibrate_shooter_panel.create_preview
        chained to occupancy_mask on pure temporary synthetic images.
        Confirms advisory result (metadata only; no gameplay flags claimed),
        source image not mutated, occupancy provisional. No private fixtures.
        Offline/advisory only.
        """
        source_bytes = self.source.read_bytes()

        result = create_preview(self.source, self.output, step=50, max_width=200)

        self.assertIsInstance(result, dict)
        self.assertEqual(result["source_size"], [400, 300])
        self.assertTrue(self.output.is_file())
        # No gameplay-related claims
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("evidence_verified", False))

        # Source not mutated
        self.assertEqual(self.source.read_bytes(), source_bytes)

        # Chain to occupancy on pure synthetic board
        occupancy_board = [["red", "cyan"], ["green", "blue"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            create_preview(123, self.output)
        with self.assertRaises((TypeError, ValueError)):
            create_preview(self.source, 42)
        with self.assertRaises(ValueError):
            create_preview(self.source, self.output, step=5)
        with self.assertRaises(ValueError):
            create_preview(self.source, self.output, max_width=100)

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

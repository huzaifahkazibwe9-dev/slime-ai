"""Synthetic advisory chain: vision.median_rgb → classify_rgb → occupancy_mask.

Pure in-memory PIL image and RGB classification into a small board,
then provisional occupancy. Confirms no mutation of source, verified=False,
and no gameplay verification or taps claimed. Fail-closed on bad inputs.
GAME_TAPS_ENABLED remains False.
"""
import unittest
from PIL import Image

from vision import median_rgb, classify_rgb
from occupancy_mask import build_occupancy_mask


class VisionMedianClassifyOccupancyAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_chain_produces_provisional_occupancy(self):
        # Uniform red 5x5 image; sample interior points.
        img = Image.new("RGB", (5, 5), (255, 0, 0))
        samples = []
        for y in (1, 2, 3):
            for x in (1, 2, 3):
                rgb = median_rgb(img, x, y)
                samples.append(classify_rgb(rgb))

        # Build a 3x3 board from the classifications (all "red").
        board = [samples[i*3:(i+1)*3] for i in range(3)]
        original_board = [row[:] for row in board]

        result = build_occupancy_mask(board)

        self.assertEqual(result["verified"], False)
        self.assertEqual(result["foreground_total"], 9)
        self.assertEqual(result["foreground_counts"], {"red": 9})
        self.assertEqual(board, original_board)  # not mutated
        self.assertIsInstance(result["mask"], list)
        self.assertFalse(hasattr(result, "gameplay_verified"))

    def test_fail_closed_on_malformed_board_from_chain(self):
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

    def test_main_taps_still_disabled(self):
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

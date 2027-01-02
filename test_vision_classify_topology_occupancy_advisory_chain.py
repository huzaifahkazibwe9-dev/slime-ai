"""Synthetic advisory chain: vision.classify_rgb → color_topology.analyze_board → occupancy_mask.

Pure in-memory RGB triples classified into colour labels, assembled into a small board,
topology analyzed (components, counts, checks), then provisional occupancy mask built.
Confirms topology and occupancy remain advisory (gameplay_verified=False, verified=False),
source board not mutated, structural results only, and no gameplay verification or taps claimed.
Fail-closed on malformed inputs. GAME_TAPS_ENABLED remains False.
"""
import unittest

from vision import classify_rgb
from color_topology import analyze_board
from occupancy_mask import build_occupancy_mask


class VisionClassifyTopologyOccupancyAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_chain_produces_advisory_topology_and_occupancy(self):
        # Pure synthetic RGB samples.
        samples = [
            (255, 0, 0),    # red
            (0, 255, 0),    # green (background)
            (0, 0, 255),    # blue
            (255, 255, 0),  # yellow
        ]
        labels = [classify_rgb(rgb) for rgb in samples]
        self.assertEqual(labels, ["red", "green", "blue", "yellow"])

        # Assemble 2x2 board.
        board = [
            [labels[0], labels[1]],
            [labels[2], labels[3]],
        ]
        original_board = [row[:] for row in board]

        topology = analyze_board(board)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["pixel_removal_verified"])
        self.assertFalse(topology["game_taps_enabled"])
        self.assertEqual(topology["total_cells"], 4)
        self.assertTrue(topology["checks"]["all_cells_accounted_for"])
        self.assertEqual(board, original_board)  # not mutated

        occupancy = build_occupancy_mask(board)
        self.assertEqual(occupancy["verified"], False)
        # green is background; red/blue/yellow are foreground
        self.assertEqual(occupancy["foreground_total"], 3)
        self.assertIn("red", occupancy["foreground_counts"])
        self.assertNotIn("green", occupancy["foreground_counts"])
        self.assertEqual(board, original_board)  # still not mutated

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            analyze_board(None)
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([[]])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            classify_rgb([1, 2])  # wrong length

    def test_main_taps_still_disabled(self):
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

"""Synthetic advisory chain: vision.classify_rgb → region_graph.build_region_graph → occupancy_mask.

Pure in-memory RGB triples classified into colour labels, assembled into a small board,
region graph built (regions, adjacency, checks), then provisional occupancy mask built.
Confirms region graph remains structural/advisory (no gameplay verification flags),
occupancy verified=False, source board not mutated, structural results only,
and no gameplay verification or taps claimed. Fail-closed on malformed inputs.
GAME_TAPS_ENABLED remains False.
"""
import copy
import unittest

from vision import classify_rgb
from region_graph import build_region_graph
from occupancy_mask import build_occupancy_mask
import main


class VisionClassifyRegionGraphOccupancyAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_chain_produces_advisory_region_graph_and_occupancy(self):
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
        original_board = copy.deepcopy(board)

        graph = build_region_graph(board)
        self.assertEqual(graph["total_cells"], 4)
        self.assertEqual(graph["region_count"], 4)
        self.assertTrue(graph["checks"]["all_occupied_cells_assigned"])
        self.assertTrue(graph["checks"]["all_regions_nonempty"])
        self.assertTrue(graph["checks"]["region_sizes_sum_to_board"])
        # No gameplay verification flags claimed
        self.assertFalse(graph["gameplay_verified"])
        self.assertFalse(graph["game_taps_enabled"])
        self.assertNotIn("verified", graph)  # or check if present and False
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
            build_region_graph(None)
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([[]])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            classify_rgb([1, 2])  # wrong length

    def test_main_taps_still_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for color components + topology + occupancy.

Chains color_components.find_components to color_topology.analyze_board
and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data.
Confirms structural/advisory outputs only (no verified or gameplay flags claimed),
cell-count consistency between components and topology, inputs not mutated,
occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and
fail-closed TypeError/ValueError on malformed boards.

Offline/advisory only. No private fixtures. No gameplay taps.
"""

import copy
import unittest

from color_components import find_components
from color_topology import analyze_board
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board():
    """Minimal rectangular board with connected components (all string colours)."""
    return [
        ["red", "red", "cyan"],
        ["white", "blue", "blue"],
        ["red", "cyan", "blue"],
    ]


class ColorComponentsTopologyOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.occupancy_board = copy.deepcopy(self.board)
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_color_components_topology_occupancy_chain(self):
        """Chain component finding to topology analysis and occupancy mask.

        Confirms:
        - components and topology remain structural/advisory (no verified or gameplay flags)
        - total cells consistent across reports
        - inputs not mutated
        - occupancy provisional (verified=False)
        - main.GAME_TAPS_ENABLED remains False
        """
        # Component analysis (structural)
        components = find_components(self.board)
        self.assertIsInstance(components, dict)
        # No gameplay verification claimed
        self.assertNotIn("verified", components)
        self.assertNotIn("gameplay_verified", components)
        self.assertNotIn("game_taps_enabled", components)

        # Topology analysis (structural)
        topology = analyze_board(self.board)
        self.assertIsInstance(topology, dict)
        self.assertIn("colour_counts", topology)
        self.assertIn("components", topology)
        self.assertNotIn("verified", topology)
        self.assertFalse(topology["gameplay_verified"])
        self.assertFalse(topology["game_taps_enabled"])

        # Cell-count consistency
        total_component_cells = sum(
            comp["size"] for comps in components.values() for comp in comps
        )
        total_topology_cells = sum(topology["colour_counts"].values())
        self.assertEqual(total_component_cells, total_topology_cells)
        self.assertEqual(total_component_cells, topology.get("total_cells", total_topology_cells))

        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)

        # Occupancy mask (provisional)
        mask = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(mask, dict)
        self.assertFalse(mask["verified"])
        self.assertIn("mask", mask)
        self.assertIn("foreground_total", mask)
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains disabled
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))

    def test_fail_closed_on_malformed_board(self):
        """Reject non-list, non-rectangular, and non-string cells with TypeError/ValueError."""
        with self.assertRaises((TypeError, ValueError)):
            find_components(None)
        with self.assertRaises((TypeError, ValueError)):
            find_components("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red"], ["red", "blue"]])  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            find_components([[1, 2], [3, 4]])  # non-string cells
        with self.assertRaises((TypeError, ValueError)):
            find_components([[None, "red"]])  # None cell

        with self.assertRaises((TypeError, ValueError)):
            analyze_board(None)
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["red"], ["red", "blue"]])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([[None]])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([])  # empty

        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("bad")

        # Safety flag still false after rejections
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))


if __name__ == "__main__":
    unittest.main()

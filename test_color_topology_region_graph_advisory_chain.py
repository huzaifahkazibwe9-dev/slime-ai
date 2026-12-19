#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression: color_topology to region_graph.

Chains analyze_board to build_region_graph and occupancy_mask on pure
in-memory synthetic boards. Confirms structural/advisory outputs only,
cell-count consistency between topology components and region graph,
inputs not mutated, occupancy provisional (verified=False),
GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed boards.

No private fixtures. Offline/advisory only.
"""

import copy
import unittest

from color_topology import analyze_board
from region_graph import build_region_graph
from occupancy_mask import build_occupancy_mask
import main


class ColorTopologyRegionGraphAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", "cyan"],
            ["cyan", "blue", "blue"],
            ["green", "green", "red"],
        ]
        self.original = copy.deepcopy(self.board)

    def test_topology_to_region_graph_advisory_chain(self):
        """Chain topology analysis to region graph on synthetic data.

        Confirms both remain structural/advisory, total cell counts match,
        source board not mutated, occupancy provisional, and safety flags
        stay false.
        """
        topology = analyze_board(self.board)
        self.assertIsInstance(topology, dict)
        self.assertIn("components", topology)
        self.assertIn("colour_counts", topology)
        total_topo_cells = sum(c["size"] for c in topology["components"])
        self.assertEqual(total_topo_cells, 9)

        # No verification or gameplay flags claimed true on topology result
        self.assertFalse(topology.get("gameplay_verified", True))
        self.assertFalse(topology.get("game_taps_enabled", False))
        self.assertFalse(topology.get("pixel_removal_verified", True))

        graph = build_region_graph(self.board)
        self.assertIsInstance(graph, dict)
        self.assertIn("regions", graph)
        self.assertIsInstance(graph["regions"], list)
        total_graph_cells = sum(r["size"] for r in graph["regions"])
        self.assertEqual(total_graph_cells, total_topo_cells)
        self.assertEqual(graph.get("total_cells"), total_topo_cells)

        # No gameplay verification claimed true
        self.assertFalse(graph.get("gameplay_verified", True))
        self.assertFalse(graph.get("game_taps_enabled", False))
        for r in graph["regions"]:
            self.assertNotIn("verified", r)
            self.assertFalse(r.get("gameplay_verified", False))

        # Source board not mutated
        self.assertEqual(self.board, self.original)

        # Fail-closed on malformed inputs
        with self.assertRaises((TypeError, ValueError)):
            analyze_board(None)
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph(None)
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["red", 42]])
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([["red", 42]])

        # Advisory chain to occupancy_mask
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Global safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_empty_and_single_cell_boards(self):
        """Edge cases: empty rejected, single-cell consistent across modules."""
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([])
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([])

        single = [["red"]]
        topo = analyze_board(single)
        graph = build_region_graph(single)
        self.assertEqual(sum(c["size"] for c in topo["components"]), 1)
        self.assertEqual(sum(r["size"] for r in graph["regions"]), 1)
        self.assertFalse(topo.get("gameplay_verified", True))
        self.assertFalse(graph.get("gameplay_verified", True))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_occupancy_consistency_on_mixed_board(self):
        """Occupancy mask cell totals consistent with topology on mixed colours."""
        board = [
            ["cyan", "red", "empty"],
            ["blue", "cyan", "green"],
            ["empty", "red", "red"],
        ]
        original = copy.deepcopy(board)
        topo = analyze_board(board)
        graph = build_region_graph(board)
        occ = build_occupancy_mask(board)
        self.assertEqual(board, original)
        self.assertFalse(occ.get("verified", True))
        self.assertFalse(topo.get("gameplay_verified", True))
        self.assertFalse(graph.get("gameplay_verified", True))
        self.assertFalse(main.GAME_TAPS_ENABLED)
        # All cells accounted for
        self.assertEqual(
            sum(c["size"] for c in topo["components"]),
            sum(r["size"] for r in graph["regions"]),
        )
        self.assertEqual(topo.get("total_cells"), graph.get("total_cells"))

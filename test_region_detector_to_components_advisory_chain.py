#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression: region_detector to color_components.

Chains find_connected_regions to find_components and occupancy_mask on pure
in-memory synthetic boards. Confirms structural/advisory outputs only,
cell-count consistency between regions and components, inputs not mutated,
occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False,
and fail-closed TypeError/ValueError on malformed boards.

No private fixtures. Offline/advisory only.
"""

import copy
import unittest

from occupancy_mask import build_occupancy_mask
from region_detector import find_connected_regions
from color_components import find_components
import main


class RegionDetectorToComponentsAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", "cyan"],
            ["cyan", "blue", "blue"],
            ["green", "green", "red"],
        ]
        self.original = copy.deepcopy(self.board)

    def test_region_detector_to_components_advisory_chain(self):
        """Chain region detection to colour components on synthetic data.

        Confirms both remain structural/advisory, total cell counts match
        non-background cells, source board not mutated, occupancy provisional,
        and safety flags stay false.
        """
        regions = find_connected_regions(self.board)
        self.assertIsInstance(regions, list)
        self.assertEqual(len(regions), 4)
        total_region_cells = sum(r["size"] for r in regions)
        self.assertEqual(total_region_cells, 7)  # non-cyan (includes green)

        # No verification or gameplay flags on regions
        for r in regions:
            self.assertNotIn("verified", r)
            self.assertFalse(r.get("gameplay_verified"))
            self.assertFalse(r.get("game_taps_enabled"))
            self.assertFalse(r.get("live_execution_allowed"))

        # Colour components (treat cyan as a colour; find_components accepts it)
        components = find_components(self.board)
        self.assertIsInstance(components, dict)
        self.assertIn("red", components)
        self.assertIn("blue", components)
        self.assertIn("green", components)
        self.assertIn("cyan", components)

        total_component_cells = sum(
            item["size"] for items in components.values() for item in items
        )
        self.assertEqual(total_component_cells, 9)  # full board

        # Non-background component cells should match region cells
        non_bg_component_cells = sum(
            item["size"]
            for colour, items in components.items()
            if colour != "cyan"
            for item in items
        )
        self.assertEqual(non_bg_component_cells, total_region_cells)

        # No gameplay verification claimed on components
        for colour, items in components.items():
            for item in items:
                self.assertNotIn("verified", item)
                self.assertNotIn("gameplay_verified", item)

        # Source board not mutated
        self.assertEqual(self.board, self.original)

        # Fail-closed on malformed inputs for both
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions(None)
        with self.assertRaises((TypeError, ValueError)):
            find_components(None)
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([["red", 42]])
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red", 42]])

        # Advisory chain to occupancy_mask
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("foreground_total"), 5)  # cyan+green are background

        # Global safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_empty_and_single_cell_edges(self):
        """Edge cases: all-background and single-cell boards remain advisory."""
        bg_only = [["cyan", "cyan"], ["cyan", "cyan"]]
        regions = find_connected_regions(bg_only)
        self.assertEqual(regions, [])
        components = find_components(bg_only)
        self.assertIn("cyan", components)
        self.assertEqual(sum(i["size"] for i in components["cyan"]), 4)

        single = [["red"]]
        regions = find_connected_regions(single)
        self.assertEqual(len(regions), 1)
        self.assertEqual(regions[0]["size"], 1)
        components = find_components(single)
        self.assertEqual(components["red"][0]["size"], 1)

        occupancy = build_occupancy_mask(single)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

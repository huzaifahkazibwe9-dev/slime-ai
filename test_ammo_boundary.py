"""Unit tests for ammunition-boundary behaviour in sequential_firing_simulator.

These tests exercise pure offline simulation with synthetic boards only.
They do not load private fixtures, perform gameplay actions, or modify
caller-owned boards.
"""

import unittest

from sequential_firing_simulator import simulate_shooter


class AmmoBoundaryTests(unittest.TestCase):
    def test_final_shot_at_board_boundary_reports_exhaustion(self):
        result = simulate_shooter(
            [["cyan"]],
            {
                "direction": "top_down",
                "lane": 0,
                "colour": "cyan",
                "ammo": 1,
            },
            1,
        )
        self.assertEqual(result["status"], "AMMO_EXHAUSTED")
        self.assertEqual(result["shots_used"], 1)
        self.assertIsNone(result["next_cell"])

    def test_empty_cells_after_final_shot_do_not_change_exhaustion(self):
        result = simulate_shooter(
            [["cyan"], [None], [None]],
            {
                "direction": "top_down",
                "lane": 0,
                "colour": "cyan",
                "ammo": 1,
            },
            1,
        )
        self.assertEqual(result["status"], "AMMO_EXHAUSTED")

    def test_exhaustion_identifies_next_occupied_cell(self):
        result = simulate_shooter(
            [["cyan"], ["white"]],
            {
                "direction": "top_down",
                "lane": 0,
                "colour": "cyan",
                "ammo": 1,
            },
            1,
        )
        self.assertEqual(result["status"], "AMMO_EXHAUSTED")
        self.assertEqual(result["next_cell"], [1, 0])
        self.assertEqual(result["next_cell_colour"], "white")

    def test_unused_ammunition_reports_lane_cleared(self):
        result = simulate_shooter(
            [["cyan"]],
            {
                "direction": "top_down",
                "lane": 0,
                "colour": "cyan",
                "ammo": 2,
            },
            1,
        )
        self.assertEqual(result["status"], "LANE_CLEARED")
        self.assertEqual(result["remaining_ammo"], 1)

    def test_empty_lane_with_zero_ammunition_reports_lane_cleared(self):
        result = simulate_shooter(
            [[None]],
            {
                "direction": "top_down",
                "lane": 0,
                "colour": "cyan",
                "ammo": 0,
            },
            1,
        )
        self.assertEqual(result["status"], "LANE_CLEARED")
        self.assertEqual(result["shots_used"], 0)


if __name__ == "__main__":
    unittest.main()

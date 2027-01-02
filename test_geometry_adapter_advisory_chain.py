#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for geometry_adapter.apply_geometry.

Uses only in-memory synthetic data. Does not enable gameplay taps, purchases,
or depend on private Level 39 fixtures.
"""

import copy
import unittest

from game_state import Shooter
from geometry_adapter import apply_geometry
from occupancy_mask import build_occupancy_mask
import main


class GeometryAdapterAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.shooter = Shooter(id="bottom_1", color="cyan", ammo=5, direction="up")
        self.original_shooter_fields = {
            "x": self.shooter.x,
            "y": self.shooter.y,
            "direction": self.shooter.direction,
            "accessible": self.shooter.accessible,
            "screen_center": self.shooter.screen_center,
            "screen_center_verified": self.shooter.screen_center_verified,
        }
        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.screen_center = [400, 1500]
        self.image_size = [1080, 2220]

    def test_synthetic_geometry_adapter_advisory_chain(self):
        """Extend synthetic offline pipeline with geometry_adapter.apply_geometry
        chained to occupancy_mask on pure in-memory synthetic data. Confirms
        advisory geometry result with accessible remaining False (no gameplay
        access granted), inputs not mutated beyond intended geometry fields,
        occupancy provisional, and fail-closed TypeError/ValueError on invalid
        inputs. No private fixtures. Offline/advisory only.
        """
        result = apply_geometry(
            self.shooter,
            self.screen_center,
            "bottom",
            self.image_size,
            position_verified=True,
        )
        self.assertIsInstance(result, dict)
        self.assertIn("origin", result)
        self.assertIn("direction", result)
        self.assertIn("first_board_cell", result)
        # Geometry updates the shooter coordinates and direction but never grants access
        self.assertFalse(self.shooter.accessible)
        self.assertTrue(self.shooter.screen_center_verified)
        self.assertEqual(self.shooter.screen_center, tuple(self.screen_center))
        self.assertEqual(self.shooter.direction, result["direction"])
        self.assertEqual((self.shooter.x, self.shooter.y), result["origin"])

        # Chain to occupancy_mask on independent synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("live_execution_allowed", False))
        self.assertFalse(result.get("actual_firing_verified", False))

    def test_fail_closed_on_malformed_inputs(self):
        # Non-Shooter
        with self.assertRaises(TypeError):
            apply_geometry("not-a-shooter", self.screen_center, "bottom", self.image_size, True)
        with self.assertRaises(TypeError):
            apply_geometry(None, self.screen_center, "bottom", self.image_size, True)

        # Bad segment
        with self.assertRaises(TypeError):
            apply_geometry(self.shooter, self.screen_center, 123, self.image_size, True)
        with self.assertRaises(ValueError):
            apply_geometry(self.shooter, self.screen_center, "unknown", self.image_size, True)
        with self.assertRaises(ValueError):
            apply_geometry(self.shooter, self.screen_center, "", self.image_size, True)

        # Bad screen_center
        with self.assertRaises(TypeError):
            apply_geometry(self.shooter, "bad", "bottom", self.image_size, True)
        with self.assertRaises(TypeError):
            apply_geometry(self.shooter, [400], "bottom", self.image_size, True)
        with self.assertRaises(TypeError):
            apply_geometry(self.shooter, [400, True], "bottom", self.image_size, True)

        # Bad image_size
        with self.assertRaises(TypeError):
            apply_geometry(self.shooter, self.screen_center, "bottom", "bad", True)
        with self.assertRaises(TypeError):
            apply_geometry(self.shooter, self.screen_center, "bottom", [1080], True)

        # position_verified must be exactly True
        with self.assertRaises(ValueError):
            apply_geometry(self.shooter, self.screen_center, "bottom", self.image_size, False)
        with self.assertRaises(ValueError):
            apply_geometry(self.shooter, self.screen_center, "bottom", self.image_size, 1)
        with self.assertRaises(ValueError):
            apply_geometry(self.shooter, self.screen_center, "bottom", self.image_size, None)


if __name__ == "__main__":
    unittest.main()

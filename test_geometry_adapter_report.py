import unittest
from copy import deepcopy

from game_state import Shooter
from geometry_adapter import apply_geometry, apply_geometry_report


class TestApplyGeometryReport(unittest.TestCase):
    def _shooter(self):
        return Shooter(id="test_shooter", color="red", ammo=10)

    def test_valid_synthetic_success(self):
        shooter = self._shooter()
        report = apply_geometry_report(
            shooter, (100, 200), "top", (1080, 1920), True
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("origin", report["result"])
        self.assertIn("direction", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Underlying mutation is expected and preserved
        self.assertFalse(shooter.accessible)
        self.assertTrue(shooter.screen_center_verified)

    def test_invalid_shooter_type_error(self):
        report = apply_geometry_report(
            "not a shooter", (100, 200), "top", (1080, 1920), True
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Shooter", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_bad_screen_center_type_error(self):
        shooter = self._shooter()
        report = apply_geometry_report(
            shooter, "bad", "top", (1080, 1920), True
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("sequence of two numbers", report["error"])

    def test_unverified_position_value_error(self):
        shooter = self._shooter()
        report = apply_geometry_report(
            shooter, (100, 200), "top", (1080, 1920), False
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("explicitly verified", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_flags_on_error_and_success(self):
        shooter = self._shooter()
        ok_report = apply_geometry_report(
            shooter, (50, 60), "left", (800, 600), True
        )
        bad_report = apply_geometry_report(
            None, (50, 60), "left", (800, 600), True
        )
        for report in (ok_report, bad_report):
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_underlying_contract_unchanged(self):
        shooter = self._shooter()
        direct = apply_geometry(
            shooter, (10, 20), "bottom", (640, 480), True
        )
        shooter2 = self._shooter()
        wrapped = apply_geometry_report(
            shooter2, (10, 20), "bottom", (640, 480), True
        )
        self.assertTrue(wrapped["ok"])
        self.assertEqual(direct["origin"], wrapped["result"]["origin"])
        self.assertEqual(direct["direction"], wrapped["result"]["direction"])
        self.assertEqual(direct["game_taps_enabled"], wrapped["result"]["game_taps_enabled"])

    def test_no_extra_mutation_by_wrapper(self):
        shooter = self._shooter()
        original_id = shooter.id
        original_color = shooter.color
        original_ammo = shooter.ammo
        report = apply_geometry_report(
            shooter, (30, 40), "right", (1920, 1080), True
        )
        self.assertTrue(report["ok"])
        # Identity fields not mutated by geometry application
        self.assertEqual(shooter.id, original_id)
        self.assertEqual(shooter.color, original_color)
        self.assertEqual(shooter.ammo, original_ammo)
        # Accessible remains False (safety)
        self.assertFalse(shooter.accessible)


if __name__ == "__main__":
    unittest.main()

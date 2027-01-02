import unittest

from conveyor_simulator import ConveyorSimulator, Shooter, SimulatorConfig, create_simulator


class ConveyorSimulatorEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.sim = create_simulator([
            {"id": "a", "group_id": "pair", "ammo": 10},
            {"id": "b", "group_id": "pair", "ammo": 10},
        ])

    def test_select_group_rejects_non_string_id(self):
        with self.assertRaises(TypeError):
            self.sim.select_group(None)
        with self.assertRaises(TypeError):
            self.sim.select_group(123)
        with self.assertRaises(TypeError):
            self.sim.select_group(True)
        with self.assertRaises(TypeError):
            self.sim.select_group("")
        with self.assertRaises(TypeError):
            self.sim.select_group("   ")

    def test_select_group_rejects_unknown_after_validation(self):
        self.assertFalse(self.sim.select_group("missing"))
        self.assertEqual(len(self.sim.active), 0)

    def test_record_shots_rejects_non_string_id(self):
        self.sim.select_group("pair")
        with self.assertRaises(TypeError):
            self.sim.record_shots(None, 1)
        with self.assertRaises(TypeError):
            self.sim.record_shots(123, 1)
        with self.assertRaises(TypeError):
            self.sim.record_shots("", 1)
        with self.assertRaises(TypeError):
            self.sim.record_shots("   ", 1)

    def test_record_shots_rejects_invalid_shots_and_missing(self):
        self.sim.select_group("pair")
        self.assertFalse(self.sim.record_shots("a", -1))
        self.assertFalse(self.sim.record_shots("a", True))
        self.assertFalse(self.sim.record_shots("missing", 1))
        self.assertEqual(self.sim._by_id["a"].ammo, 10)

    def test_reactivate_group_rejects_non_string_id(self):
        with self.assertRaises(TypeError):
            self.sim.reactivate_group(None)
        with self.assertRaises(TypeError):
            self.sim.reactivate_group(123)
        with self.assertRaises(TypeError):
            self.sim.reactivate_group("")
        with self.assertRaises(TypeError):
            self.sim.reactivate_group("   ")

    def test_valid_path_remains_advisory_and_unmutated_flags(self):
        original_ammo = self.sim._by_id["a"].ammo
        self.assertTrue(self.sim.select_group("pair"))
        self.assertTrue(self.sim.record_shots("a", 2))
        self.assertEqual(self.sim._by_id["a"].ammo, original_ammo - 2)
        report = self.sim.report()
        self.assertTrue(report["simulation_only"])
        self.assertFalse(report["live_actions_performed"])
        self.assertFalse(report["live_taps_enabled"])
        self.assertFalse(report["timing_calibrated_to_game"])
        self.assertFalse(getattr(self.sim, "live_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()

"""Synthetic regression confirming safety flags remain disabled across core modules.

No private fixtures, no filesystem access beyond imports, no gameplay taps.
"""
import unittest


class SafetyFlagsRegressionTest(unittest.TestCase):
    def test_core_modules_keep_taps_disabled(self):
        import main
        import planning_gate
        import powerup_planner
        import command_dispatcher
        import readiness_coordinator

        self.assertFalse(main.GAME_TAPS_ENABLED)
        # These modules do not define a top-level GAME_TAPS_ENABLED; absence is safe.
        self.assertFalse(getattr(planning_gate, "GAME_TAPS_ENABLED", False))
        self.assertFalse(getattr(powerup_planner, "GAME_TAPS_ENABLED", False))
        self.assertFalse(command_dispatcher.TAP_ENABLED)
        self.assertFalse(getattr(readiness_coordinator, "GAME_TAPS_ENABLED", False))

        # Ensure no module claims verification when the attribute exists.
        self.assertFalse(getattr(planning_gate, "GAMEPLAY_VERIFIED", False))
        self.assertFalse(getattr(powerup_planner, "GAMEPLAY_VERIFIED", False))


if __name__ == "__main__":
    unittest.main()

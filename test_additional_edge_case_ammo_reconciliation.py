#!/usr/bin/env python3
"""Additional synthetic offline edge-case regression for ammo_reconciliation.

Confirms fail-closed behaviour on negative integer counts and that the
function remains advisory (never claims verified or enables taps).

Pure in-memory only. No private fixtures. No gameplay actions.
"""

import unittest

from ammo_reconciliation import reconcile_simulated_ammo
import main


class AdditionalAmmoEdgeCaseTests(unittest.TestCase):
    def test_negative_integer_values_fail_closed(self):
        """Negative counts are rejected as invalid ammunition."""
        for bad in (-1, -10, -100):
            result = reconcile_simulated_ammo(bad, 0, 0)
            self.assertEqual(result["status"], "INVALID_AMMUNITION_COUNTS")
            result = reconcile_simulated_ammo(5, bad, 0)
            self.assertEqual(result["status"], "INVALID_AMMUNITION_COUNTS")
            result = reconcile_simulated_ammo(5, 0, bad)
            self.assertEqual(result["status"], "INVALID_AMMUNITION_COUNTS")

    def test_reconcile_never_enables_taps_or_claims_verified(self):
        """Advisory only: GAME_TAPS_ENABLED stays False; no verified claim."""
        result = reconcile_simulated_ammo(10, 3, 7)
        self.assertNotEqual(result.get("game_taps_enabled"), True)
        self.assertNotEqual(result.get("gameplay_verified"), True)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        result = reconcile_simulated_ammo(10, 3, 6)  # mismatch
        self.assertNotEqual(result.get("game_taps_enabled"), True)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

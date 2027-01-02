"""Additional synthetic fail-closed and safety regressions for ammo_reconciliation.

In-memory only. No private fixtures. Taps remain disabled.
"""
import unittest

from ammo_reconciliation import validate_ammo_observation, reconcile_simulated_ammo


class AmmoReconciliationExtraSafetyTests(unittest.TestCase):
    def test_validate_rejects_non_string_position(self):
        with self.assertRaises(TypeError):
            validate_ammo_observation(123, 5, {})

    def test_validate_rejects_empty_position(self):
        with self.assertRaises(TypeError):
            validate_ammo_observation("   ", 5, {})

    def test_validate_rejects_non_dict_observations(self):
        with self.assertRaises(TypeError):
            validate_ammo_observation("pos1", 5, None)
        with self.assertRaises(TypeError):
            validate_ammo_observation("pos1", 5, [])

    def test_validate_never_claims_verified_without_full_provenance(self):
        # Missing user confirmation and other fields; ammo is valid so retained
        result = validate_ammo_observation("pos1", 5, {"position_id": "pos1"})
        self.assertFalse(result["verified"])
        self.assertEqual(result["ammo"], 5)
        self.assertFalse(result["checks"]["explicit_user_confirmation"])
        self.assertFalse(result["checks"]["capture_session_present"])

    def test_reconcile_rejects_non_integers_and_negatives(self):
        for bad in (None, "5", 1.5, -1, True):
            result = reconcile_simulated_ammo(bad, 1, 0)
            self.assertFalse(result["consistent"])
            self.assertEqual(result["status"], "INVALID_AMMUNITION_COUNTS")
            self.assertIsNone(result["expected_remaining"])

    def test_reconcile_consistent_case_does_not_claim_gameplay(self):
        result = reconcile_simulated_ammo(10, 3, 7)
        self.assertTrue(result["consistent"])
        self.assertEqual(result["status"], "RECONCILED")
        self.assertEqual(result["expected_remaining"], 7)
        # No gameplay or tap flags present or true
        self.assertIs(result.get("game_taps_enabled"), False)
        self.assertIs(result.get("gameplay_verified"), False)

    def test_reconcile_mismatch_stays_advisory(self):
        result = reconcile_simulated_ammo(10, 3, 6)
        self.assertFalse(result["consistent"])
        self.assertEqual(result["status"], "AMMUNITION_DELTA_MISMATCH")
        self.assertEqual(result["expected_remaining"], 7)


if __name__ == "__main__":
    unittest.main()

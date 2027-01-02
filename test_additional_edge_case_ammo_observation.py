#!/usr/bin/env python3
"""Additional synthetic offline edge-case regressions for ammo_reconciliation.validate_ammo_observation.

Confirms fail-closed behaviour on type mismatches and malformed provenance fields.
The function remains advisory (never claims verified or enables taps).

Pure in-memory only. No private fixtures. No gameplay actions.
"""

import unittest

from ammo_reconciliation import validate_ammo_observation
import main


class AdditionalAmmoObservationEdgeCaseTests(unittest.TestCase):
    def test_non_string_position_id_raises(self):
        """Non-string position_id is rejected before any checks."""
        with self.assertRaises(TypeError):
            validate_ammo_observation(None, 5, {})
        with self.assertRaises(TypeError):
            validate_ammo_observation(123, 5, {})
        with self.assertRaises(TypeError):
            validate_ammo_observation("", 5, {})  # empty string also invalid

    def test_non_dict_observations_raises(self):
        """Non-dict observations rejected immediately."""
        with self.assertRaises(TypeError):
            validate_ammo_observation("pos1", 5, None)
        with self.assertRaises(TypeError):
            validate_ammo_observation("pos1", 5, "not-a-dict")
        with self.assertRaises(TypeError):
            validate_ammo_observation("pos1", 5, [1, 2, 3])

    def test_zero_ammo_with_complete_provenance_can_be_verified(self):
        """Zero is a valid non-negative integer count."""
        evidence = validate_ammo_observation(
            "bottom_1",
            0,
            {
                "position_id": "bottom_1",
                "capture_session_id": "capture-zero",
                "board_snapshot_id": "board-zero",
                "observed_at": "2026-12-20T12:00:00+03:00",
                "ammo_verified_by_user": True,
            },
        )
        self.assertTrue(evidence["verified"])
        self.assertEqual(evidence["ammo"], 0)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_missing_fields_never_verified(self):
        """Incomplete provenance never marks verified."""
        evidence = validate_ammo_observation("bottom_1", 10, {"position_id": "bottom_1"})
        self.assertFalse(evidence["verified"])
        self.assertFalse(evidence["checks"]["explicit_user_confirmation"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

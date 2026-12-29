#!/usr/bin/env python3
"""Additional edge-case regressions for annotation_validator.validate_annotation.

Covers bool ammo and slot_index (rejected because type is not int), non-string
or empty-string bonded_ids elements, and confirms a pure synthetic valid
annotation is accepted without mutation or gameplay-tap enablement.
Offline/advisory only. No private fixtures.
"""

import copy
import unittest

import main
from annotation_validator import validate_annotation


VALID = {
    "annotation_version": "1.0",
    "capture_session_id": "session-2026-12-21",
    "board_snapshot_id": "sha256:" + "a" * 64,
    "annotated_at": "2026-12-21T08:00:00+00:00",
    "annotator": "test-annotator",
    "human_confirmed": True,
    "shooters": [
        {"id": "s1", "color": "red", "ammo": 10, "slot_index": 0},
    ],
}


class AdditionalAnnotationValidatorEdgeCases(unittest.TestCase):
    def test_bool_ammo_rejected(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                data = copy.deepcopy(VALID)
                data["shooters"][0]["ammo"] = bad
                ok, errors = validate_annotation(data)
                self.assertFalse(ok)
                self.assertTrue(any("ammo must be a non-negative integer" in e for e in errors))

    def test_bool_slot_index_rejected(self):
        data = copy.deepcopy(VALID)
        data["shooters"][0]["slot_index"] = True
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("slot_index must be an integer" in e for e in errors))

    def test_bonded_ids_non_string_element_rejected(self):
        data = copy.deepcopy(VALID)
        data["shooters"][0]["bonded_ids"] = ["s2", 123, None]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("bonded_ids" in e for e in errors))

    def test_bonded_ids_empty_string_rejected(self):
        data = copy.deepcopy(VALID)
        data["shooters"][0]["bonded_ids"] = ["s2", ""]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("bonded_ids" in e for e in errors))

    def test_valid_synthetic_annotation_accepted_without_mutation_or_taps(self):
        data = copy.deepcopy(VALID)
        original = copy.deepcopy(data)
        ok, errors = validate_annotation(data)
        self.assertTrue(ok, errors)
        self.assertEqual(errors, [])
        # Inputs not mutated
        self.assertEqual(data, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_non_dict_direct_input(self):
        with self.assertRaises(TypeError):
            validate_annotation(None)
        with self.assertRaises(TypeError):
            validate_annotation(42)
        with self.assertRaises(TypeError):
            validate_annotation([])


    def test_float_ammo_rejected(self):
        data = copy.deepcopy(VALID)
        data["shooters"][0]["ammo"] = 10.5
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("ammo must be a non-negative integer" in e for e in errors))

    def test_negative_ammo_rejected(self):
        data = copy.deepcopy(VALID)
        data["shooters"][0]["ammo"] = -1
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("ammo must be a non-negative integer" in e for e in errors))


if __name__ == "__main__":
    unittest.main()

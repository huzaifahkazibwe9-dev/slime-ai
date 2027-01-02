import json
import tempfile
import unittest
from pathlib import Path

from annotation_validator import validate_annotation, load_and_validate


VALID = {
    "annotation_version": "1.0",
    "capture_session_id": "session-test-001",
    "board_snapshot_id": "sha256:" + "a" * 64,
    "annotated_at": "2026-11-26T12:00:00+00:00",
    "annotator": "test-human",
    "human_confirmed": True,
    "shooters": [
        {"id": "s1", "color": "red", "ammo": 10, "slot_index": 0}
    ],
}


class AnnotationValidatorTests(unittest.TestCase):
    def test_valid_annotation_accepted(self):
        ok, errors = validate_annotation(VALID)
        self.assertTrue(ok, errors)
        self.assertEqual(errors, [])

    def test_missing_human_confirmed_rejected(self):
        data = dict(VALID)
        del data["human_confirmed"]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("human_confirmed" in e for e in errors))

    def test_human_confirmed_false_rejected(self):
        data = dict(VALID)
        data["human_confirmed"] = False
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("human_confirmed" in e for e in errors))

    def test_human_confirmed_string_rejected(self):
        data = dict(VALID)
        data["human_confirmed"] = "true"
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)

    def test_bad_snapshot_rejected(self):
        data = dict(VALID)
        data["board_snapshot_id"] = "not-a-hash"
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("board_snapshot_id" in e for e in errors))

    def test_negative_ammo_rejected(self):
        data = dict(VALID)
        data["shooters"] = [{"id": "s1", "color": "red", "ammo": -1}]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("ammo" in e for e in errors))

    def test_zero_ammo_accepted(self):
        data = dict(VALID)
        data["shooters"] = [{"id": "s1", "color": "red", "ammo": 0}]
        ok, errors = validate_annotation(data)
        self.assertTrue(ok, errors)

    def test_string_ammo_rejected(self):
        data = dict(VALID)
        data["shooters"] = [{"id": "s1", "color": "red", "ammo": "10"}]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)

    def test_float_ammo_rejected(self):
        data = dict(VALID)
        data["shooters"] = [{"id": "s1", "color": "red", "ammo": 10.0}]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)

    def test_non_integer_slot_index_rejected(self):
        data = dict(VALID)
        data["shooters"] = [{"id": "s1", "color": "red", "ammo": 10, "slot_index": "0"}]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)

    def test_slot_index_out_of_range_rejected(self):
        data = dict(VALID)
        data["shooters"] = [{"id": "s1", "color": "red", "ammo": 10, "slot_index": 12}]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)

    def test_duplicate_slot_index_rejected(self):
        data = dict(VALID)
        data["shooters"] = [
            {"id": "s1", "color": "red", "ammo": 10, "slot_index": 0},
            {"id": "s2", "color": "blue", "ammo": 5, "slot_index": 0},
        ]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)

    def test_empty_shooters_list_accepted_when_confirmed(self):
        data = dict(VALID)
        data["shooters"] = []
        ok, errors = validate_annotation(data)
        self.assertTrue(ok, errors)

    def test_notes_must_be_string_when_present(self):
        data = dict(VALID)
        data["notes"] = 123
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)

    def test_notes_none_rejected(self):
        data = dict(VALID)
        data["notes"] = None
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("notes" in e for e in errors))

    def test_bonded_group_of_three_accepted(self):
        data = dict(VALID)
        data["shooters"] = [
            {"id": "s1", "color": "red", "ammo": 10, "bonded_ids": ["s2", "s3"]},
            {"id": "s2", "color": "red", "ammo": 10, "bonded_ids": ["s1", "s3"]},
            {"id": "s3", "color": "red", "ammo": 10, "bonded_ids": ["s1", "s2"]},
        ]
        ok, errors = validate_annotation(data)
        self.assertTrue(ok, errors)

    def test_bonded_group_of_four_rejected(self):
        data = dict(VALID)
        data["shooters"] = [
            {"id": "s1", "color": "red", "ammo": 10, "bonded_ids": ["s2", "s3", "s4"]},
            {"id": "s2", "color": "red", "ammo": 10, "bonded_ids": ["s1", "s3", "s4"]},
            {"id": "s3", "color": "red", "ammo": 10, "bonded_ids": ["s1", "s2", "s4"]},
            {"id": "s4", "color": "red", "ammo": 10, "bonded_ids": ["s1", "s2", "s3"]},
        ]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("exceeds size 3" in e for e in errors))

    def test_asymmetric_bond_rejected(self):
        data = dict(VALID)
        data["shooters"] = [
            {"id": "s1", "color": "red", "ammo": 10, "bonded_ids": ["s2"]},
            {"id": "s2", "color": "blue", "ammo": 5},
        ]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("asymmetric" in e for e in errors))

    def test_self_reference_bond_rejected(self):
        data = dict(VALID)
        data["shooters"] = [
            {"id": "s1", "color": "red", "ammo": 10, "bonded_ids": ["s1"]},
        ]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("self-reference" in e for e in errors))

    def test_unknown_bonded_id_rejected(self):
        data = dict(VALID)
        data["shooters"] = [
            {"id": "s1", "color": "red", "ammo": 10, "bonded_ids": ["missing"]},
        ]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("unknown id" in e for e in errors))

    def test_duplicate_bonded_id_rejected(self):
        data = dict(VALID)
        data["shooters"] = [
            {"id": "s1", "color": "red", "ammo": 10, "bonded_ids": ["s2", "s2"]},
            {"id": "s2", "color": "blue", "ammo": 5, "bonded_ids": ["s1"]},
        ]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)

    def test_whitespace_only_id_rejected(self):
        data = dict(VALID)
        data["shooters"] = [{"id": "   ", "color": "red", "ammo": 10}]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)

    def test_whitespace_only_color_rejected(self):
        data = dict(VALID)
        data["shooters"] = [{"id": "s1", "color": "   ", "ammo": 10}]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)

    def test_annotator_non_string_rejected(self):
        data = dict(VALID)
        data["annotator"] = 42
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("annotator" in e for e in errors))

    def test_capture_session_id_non_string_rejected(self):
        data = dict(VALID)
        data["capture_session_id"] = 12345
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("capture_session_id" in e for e in errors))

    def test_session_id_starts_with_non_alphanumeric_rejected(self):
        data = dict(VALID)
        data["capture_session_id"] = "-starts-with-dash"
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("capture_session_id" in e for e in errors))

    def test_missing_color_key_rejected(self):
        data = dict(VALID)
        data["shooters"] = [{"id": "s1", "ammo": 10}]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("color" in e for e in errors))

    def test_whitespace_only_bonded_id_rejected(self):
        data = dict(VALID)
        data["shooters"] = [
            {"id": "s1", "color": "red", "ammo": 10, "bonded_ids": ["   "]},
            {"id": "s2", "color": "blue", "ammo": 5},
        ]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("bonded_ids" in e for e in errors))

    def test_invalid_annotation_type_raises_typeerror(self):
        """Non-dict/non-path inputs must fail closed with TypeError."""
        for bad in (None, 42, True, [], 3.14):
            with self.assertRaises(TypeError):
                validate_annotation(bad)

    def test_bool_ammo_rejected(self):
        """bool is not a valid ammo count (int subclass but distinct)."""
        data = dict(VALID)
        data["shooters"] = [{"id": "s1", "color": "red", "ammo": True}]
        ok, errors = validate_annotation(data)
        self.assertFalse(ok)
        self.assertTrue(any("ammo" in e for e in errors))


if __name__ == "__main__":
    unittest.main()


class AnnotationValidatorReportTests(unittest.TestCase):
    def test_report_includes_safety_flags_on_valid(self):
        from annotation_validator import validate_annotation_report
        report = validate_annotation_report(VALID)
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], [])
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_report_includes_safety_flags_on_invalid(self):
        from annotation_validator import validate_annotation_report
        data = dict(VALID)
        data["human_confirmed"] = False
        report = validate_annotation_report(data)
        self.assertFalse(report["ok"])
        self.assertTrue(any("human_confirmed" in e for e in report["errors"]))
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_report_fail_closed_on_bad_input(self):
        from annotation_validator import validate_annotation_report
        with self.assertRaises(TypeError):
            validate_annotation_report(None)
        with self.assertRaises(TypeError):
            validate_annotation_report(42)

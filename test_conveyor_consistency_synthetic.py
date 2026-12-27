import unittest
import copy
from conveyor_consistency_auditor import build_consistency_report

EXPECTED_ORDER = ["bottom", "right", "top", "left"]

def make_valid_timeline_and_original():
    """Create a minimal valid in-memory timeline and original observations."""
    original = {
        "bottom_1": {"position_id": "bottom_1", "ammo": 10, "colour": "white"},
        "right_2": {"position_id": "right_2", "ammo": 8, "colour": "white"},
        "top_2": {"position_id": "top_2", "ammo": 5, "colour": "white"},
        "left_1": {"position_id": "left_1", "ammo": 5, "colour": "white"},
        "bottom_2": {"position_id": "bottom_2", "ammo": 12, "colour": "blue"},
        "right_1": {"position_id": "right_1", "ammo": 9, "colour": "blue"},
        "top_1": {"position_id": "top_1", "ammo": 4, "colour": "blue"},
        "left_2": {"position_id": "left_2", "ammo": 0, "colour": "blue"},
    }
    snapshots = [
        {
            "side": "bottom",
            "white_candidate": copy.deepcopy(original["bottom_1"]),
            "blue_cyan_candidate": copy.deepcopy(original["bottom_2"]),
        },
        {
            "side": "right",
            "white_candidate": copy.deepcopy(original["right_2"]),
            "blue_cyan_candidate": copy.deepcopy(original["right_1"]),
        },
        {
            "side": "top",
            "white_candidate": copy.deepcopy(original["top_2"]),
            "blue_cyan_candidate": copy.deepcopy(original["top_1"]),
        },
        {
            "side": "left",
            "white_candidate": copy.deepcopy(original["left_1"]),
            "blue_cyan_candidate": copy.deepcopy(original["left_2"]),
        },
    ]
    timeline = {
        "sequence": EXPECTED_ORDER[:],
        "snapshots": snapshots,
        "sequence_confirmed_by_user": False,
        "timestamps_known": False,
    }
    return timeline, original


class ConveyorConsistencySyntheticTests(unittest.TestCase):
    def test_valid_advisory_report_structure_and_safety_flags(self):
        timeline, original = make_valid_timeline_and_original()
        report = build_consistency_report(timeline, original)

        self.assertEqual(report["report_type"], "conveyor_consistency_audit")
        self.assertEqual(report["sequence"], EXPECTED_ORDER)
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(report["overall_status"], "CONSISTENT_CANDIDATE_DATA")
        self.assertIn("white", report["candidate_tracks"])
        self.assertIn("blue_cyan", report["candidate_tracks"])
        self.assertEqual(report["candidate_tracks"]["white"]["ammunition"], [10, 8, 5, 5])
        self.assertEqual(report["candidate_tracks"]["blue_cyan"]["ammunition"], [12, 9, 4, 0])
        self.assertTrue(report["candidate_tracks"]["white"]["non_increasing"])
        self.assertTrue(report["candidate_tracks"]["blue_cyan"]["non_increasing"])
        self.assertEqual(report["candidate_tracks"]["blue_cyan"]["depletion_status"], "zero_ammunition_observed")
        self.assertFalse(any(report["errors"]))

    def test_rejects_non_dict_timeline(self):
        _, original = make_valid_timeline_and_original()
        with self.assertRaises(TypeError):
            build_consistency_report(None, original)
        with self.assertRaises(TypeError):
            build_consistency_report([], original)
        with self.assertRaises(TypeError):
            build_consistency_report("timeline", original)

    def test_rejects_non_dict_original(self):
        timeline, _ = make_valid_timeline_and_original()
        with self.assertRaises(TypeError):
            build_consistency_report(timeline, None)
        with self.assertRaises(TypeError):
            build_consistency_report(timeline, [])
        with self.assertRaises(TypeError):
            build_consistency_report(timeline, "original")

    def test_rejects_invalid_original_keys_and_items(self):
        timeline, original = make_valid_timeline_and_original()
        bad_original = {"": original["bottom_1"]}
        with self.assertRaises(TypeError):
            build_consistency_report(timeline, bad_original)

        bad_original = {None: original["bottom_1"]}
        with self.assertRaises(TypeError):
            build_consistency_report(timeline, bad_original)

        bad_original = {"bottom_1": "not-a-dict"}
        with self.assertRaises(TypeError):
            build_consistency_report(timeline, bad_original)

    def test_rejects_non_list_snapshots(self):
        timeline, original = make_valid_timeline_and_original()
        timeline["snapshots"] = "not-a-list"
        with self.assertRaises(TypeError):
            build_consistency_report(timeline, original)

    def test_rejects_invalid_ammo_types_and_negative(self):
        timeline, original = make_valid_timeline_and_original()
        # Bool is not int
        timeline["snapshots"][0]["white_candidate"]["ammo"] = True
        report = build_consistency_report(timeline, original)
        self.assertIn("invalid ammunition", " ".join(report["errors"]))
        self.assertEqual(report["overall_status"], "INCONSISTENCIES_FOUND")
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])

        timeline, original = make_valid_timeline_and_original()
        timeline["snapshots"][0]["white_candidate"]["ammo"] = 1.5
        report = build_consistency_report(timeline, original)
        self.assertIn("invalid ammunition", " ".join(report["errors"]))

        timeline, original = make_valid_timeline_and_original()
        timeline["snapshots"][0]["white_candidate"]["ammo"] = -1
        report = build_consistency_report(timeline, original)
        self.assertIn("invalid ammunition", " ".join(report["errors"]))

        # Zero is accepted
        timeline, original = make_valid_timeline_and_original()
        timeline["snapshots"][0]["white_candidate"]["ammo"] = 0
        # Also update original to match for preservation
        original["bottom_1"]["ammo"] = 0
        timeline["snapshots"][0]["white_candidate"] = copy.deepcopy(original["bottom_1"])
        report = build_consistency_report(timeline, original)
        self.assertEqual(report["candidate_tracks"]["white"]["ammunition"][0], 0)
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])

    def test_inputs_are_not_mutated(self):
        timeline, original = make_valid_timeline_and_original()
        timeline_copy = copy.deepcopy(timeline)
        original_copy = copy.deepcopy(original)
        _ = build_consistency_report(timeline, original)
        self.assertEqual(timeline, timeline_copy)
        self.assertEqual(original, original_copy)

    def test_safety_flags_remain_false_on_error_paths(self):
        timeline, original = make_valid_timeline_and_original()
        timeline["sequence"] = ["wrong"]
        report = build_consistency_report(timeline, original)
        self.assertEqual(report["overall_status"], "INCONSISTENCIES_FOUND")
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["sequence_confirmed_by_user"])

    def test_missing_snapshots_count_reported_as_error(self):
        timeline, original = make_valid_timeline_and_original()
        timeline["snapshots"] = timeline["snapshots"][:2]
        report = build_consistency_report(timeline, original)
        self.assertTrue(any("Expected 4 timeline snapshots" in e for e in report["errors"]))
        self.assertEqual(report["overall_status"], "INCONSISTENCIES_FOUND")
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

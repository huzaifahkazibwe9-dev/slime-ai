"""Synthetic offline fail-closed regressions for conveyor_timeline.build_timeline_report.

In-memory only. No private fixtures. Safety flags remain false. No gameplay taps.
"""
import unittest

from conveyor_timeline import build_timeline_report, ORDER, WHITE_POSITIONS, BLUE_POSITIONS


def make_valid_observations():
    """Minimal valid observation dict covering all required positions."""
    observations = {}
    for i, side in enumerate(ORDER):
        white_id = WHITE_POSITIONS[i]
        blue_id = BLUE_POSITIONS[i]
        observations[white_id] = {"ammo": 10 - i, "position_id": white_id}
        observations[blue_id] = {"ammo": 20 - i, "position_id": blue_id}
    return observations


class ConveyorTimelineSyntheticTests(unittest.TestCase):
    def test_valid_observations_produce_advisory_report(self):
        observations = make_valid_observations()
        report = build_timeline_report(observations)

        self.assertEqual(report["sequence"], ORDER)
        self.assertEqual(len(report["snapshots"]), 4)
        self.assertTrue(report["sequence_confirmed_by_user"])
        self.assertFalse(report["timestamps_known"])
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])

        white_ammo = report["candidate_tracks"]["white"]["ammo"]
        blue_ammo = report["candidate_tracks"]["blue_cyan"]["ammo"]
        self.assertEqual(white_ammo, [10, 9, 8, 7])
        self.assertEqual(blue_ammo, [20, 19, 18, 17])
        self.assertTrue(report["candidate_tracks"]["white"]["non_increasing"])
        self.assertTrue(report["candidate_tracks"]["blue_cyan"]["non_increasing"])

    def test_rejects_non_dict_observations(self):
        for bad in (None, [], "dict", 42, True):
            with self.assertRaises(TypeError):
                build_timeline_report(bad)

    def test_rejects_non_string_or_empty_keys(self):
        observations = make_valid_observations()
        observations[""] = {"ammo": 1}
        with self.assertRaises(TypeError):
            build_timeline_report(observations)

        observations = make_valid_observations()
        observations[1] = {"ammo": 1}
        with self.assertRaises(TypeError):
            build_timeline_report(observations)

    def test_rejects_non_dict_observation_items(self):
        observations = make_valid_observations()
        observations["bottom_1"] = "not-a-dict"
        with self.assertRaises(TypeError):
            build_timeline_report(observations)

        observations = make_valid_observations()
        observations["bottom_1"] = None
        with self.assertRaises(TypeError):
            build_timeline_report(observations)

    def test_rejects_missing_required_positions(self):
        observations = make_valid_observations()
        del observations["bottom_1"]
        with self.assertRaises(ValueError) as cm:
            build_timeline_report(observations)
        self.assertIn("Missing observation", str(cm.exception))

    def test_rejects_invalid_ammo_types_and_negative(self):
        observations = make_valid_observations()
        observations["bottom_1"]["ammo"] = 1.5
        with self.assertRaises(ValueError):
            build_timeline_report(observations)

        observations = make_valid_observations()
        observations["bottom_1"]["ammo"] = True  # bool is subclass of int but type() is bool
        with self.assertRaises(ValueError):
            build_timeline_report(observations)

        observations = make_valid_observations()
        observations["bottom_1"]["ammo"] = -1
        with self.assertRaises(ValueError):
            build_timeline_report(observations)

        observations = make_valid_observations()
        observations["bottom_1"]["ammo"] = None
        with self.assertRaises(ValueError):
            build_timeline_report(observations)

    def test_zero_ammo_accepted(self):
        observations = make_valid_observations()
        observations["bottom_1"]["ammo"] = 0
        report = build_timeline_report(observations)
        self.assertEqual(report["candidate_tracks"]["white"]["ammo"][0], 0)
        self.assertFalse(report["gameplay_taps_enabled"])

    def test_inputs_not_mutated(self):
        observations = make_valid_observations()
        original = {k: dict(v) for k, v in observations.items()}
        build_timeline_report(observations)
        self.assertEqual(observations, original)

    def test_safety_flags_always_false_on_valid_path(self):
        report = build_timeline_report(make_valid_observations())
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("live_execution_allowed", False))


if __name__ == "__main__":
    unittest.main()

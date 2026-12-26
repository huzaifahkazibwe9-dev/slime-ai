#!/usr/bin/env python3
"""Additional edge-case regressions for shooter_loader.load_shooters.

Fail-closed TypeError/ValueError on non-str/Path path, non-dict root,
non-list visible_shooters/bonded_groups, non-dict shooter items,
empty/whitespace/non-str ids, invalid colour dicts/names, and malformed
bonded groups (size, duplicates, unknown, overlaps, invalid members).
Pure synthetic valid path produces Shooter objects with accessible=False
and no verification claims. GAME_TAPS_ENABLED remains False.
Offline/advisory only. No private fixtures. No gameplay taps.
"""

import json
import tempfile
import unittest
from pathlib import Path

import main
from shooter_loader import load_shooters


class AdditionalShooterLoaderEdgeCases(unittest.TestCase):
    def setUp(self):
        self.valid_payload = {
            "visible_shooters": [
                {
                    "id": "s1",
                    "color": {"name": "red"},
                    "ammo": 10,
                },
                {
                    "id": "s2",
                    "color": {"name": "blue"},
                    "ammo": 5,
                },
            ],
            "bonded_groups": [],
        }

    def _load(self, payload):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "detection.json"
            path.write_text(json.dumps(payload))
            return load_shooters(path)

    def test_rejects_non_str_or_path(self):
        for bad in (None, 42, [], {}, True, 1.5):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    load_shooters(bad)

    def test_rejects_non_dict_root(self):
        for bad in ([], "invalid", None, 42):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(ValueError):
                    self._load(bad)

    def test_rejects_non_list_visible_shooters(self):
        for bad in (None, {}, "invalid", 42):
            with self.subTest(bad=type(bad).__name__):
                payload = dict(self.valid_payload)
                payload["visible_shooters"] = bad
                with self.assertRaises(ValueError):
                    self._load(payload)

    def test_rejects_non_list_bonded_groups(self):
        for bad in (None, {}, "invalid"):
            with self.subTest(bad=type(bad).__name__):
                payload = dict(self.valid_payload)
                payload["bonded_groups"] = bad
                with self.assertRaises(ValueError):
                    self._load(payload)

    def test_rejects_non_list_group_items(self):
        payload = dict(self.valid_payload)
        payload["bonded_groups"] = [{"not": "list"}]
        with self.assertRaises(ValueError):
            self._load(payload)

    def test_rejects_non_dict_shooter_items(self):
        payload = dict(self.valid_payload)
        payload["visible_shooters"] = [42, self.valid_payload["visible_shooters"][0]]
        with self.assertRaises(ValueError):
            self._load(payload)

    def test_rejects_invalid_ids(self):
        for bad_id in (None, 123, True, "", "   ", "\t", [], {}):
            with self.subTest(bad_id=repr(bad_id)):
                payload = json.loads(json.dumps(self.valid_payload))
                payload["visible_shooters"][0]["id"] = bad_id
                with self.assertRaises(ValueError):
                    self._load(payload)

    def test_rejects_invalid_colour(self):
        bad_colours = (
            None,
            "red",
            42,
            [],
            {},
            {"name": ""},
            {"name": "   "},
            {"name": 123},
            {"name": True},
            {"missing": "name"},
        )
        for bad in bad_colours:
            with self.subTest(colour=repr(bad)):
                payload = json.loads(json.dumps(self.valid_payload))
                payload["visible_shooters"][0]["color"] = bad
                with self.assertRaises(ValueError):
                    self._load(payload)

    def test_rejects_malformed_bonded_groups(self):
        base = json.loads(json.dumps(self.valid_payload))
        base["bonded_groups"] = [["s1", "s2"]]

        # size 1
        payload = json.loads(json.dumps(base))
        payload["bonded_groups"] = [["s1"]]
        with self.assertRaises(ValueError):
            self._load(payload)

        # size 4
        payload = json.loads(json.dumps(base))
        payload["bonded_groups"] = [["s1", "s2", "s3", "s4"]]
        with self.assertRaises(ValueError):
            self._load(payload)

        # duplicate in group
        payload = json.loads(json.dumps(base))
        payload["bonded_groups"] = [["s1", "s1"]]
        with self.assertRaises(ValueError):
            self._load(payload)

        # unknown id
        payload = json.loads(json.dumps(base))
        payload["bonded_groups"] = [["s1", "unknown"]]
        with self.assertRaises(ValueError):
            self._load(payload)

        # invalid member type/empty
        for bad_member in (None, 123, "", "   ", True):
            with self.subTest(member=repr(bad_member)):
                payload = json.loads(json.dumps(base))
                payload["bonded_groups"] = [["s1", bad_member]]
                with self.assertRaises(ValueError):
                    self._load(payload)

        # overlapping groups
        payload = json.loads(json.dumps(base))
        payload["visible_shooters"].append({
            "id": "s3",
            "color": {"name": "green"},
            "ammo": 3,
        })
        payload["bonded_groups"] = [["s1", "s2"], ["s2", "s3"]]
        with self.assertRaises(ValueError):
            self._load(payload)

    def test_valid_synthetic_path_advisory_only(self):
        result = self._load(self.valid_payload)
        self.assertIsInstance(result, dict)
        self.assertIn("s1", result)
        self.assertIn("s2", result)
        for shooter in result.values():
            self.assertFalse(shooter.accessible)
            self.assertIsNone(shooter.group_id)
            self.assertEqual(shooter.bonded_ids, [])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_valid_bonded_group_advisory_only(self):
        payload = json.loads(json.dumps(self.valid_payload))
        payload["bonded_groups"] = [["s1", "s2"]]
        result = self._load(payload)
        self.assertEqual(result["s1"].group_id, "bond_1")
        self.assertEqual(result["s2"].group_id, "bond_1")
        self.assertEqual(sorted(result["s1"].bonded_ids), ["s2"])
        self.assertEqual(sorted(result["s2"].bonded_ids), ["s1"])
        for shooter in result.values():
            self.assertFalse(shooter.accessible)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Additional edge-case regressions for accessibility_utils.normalize_accessible_ids.

Fail-closed TypeError/ValueError on bool items, non-str/non-int items,
empty/whitespace strings, and non-iterables. Pure synthetic valid path
produces a set of string IDs with no side effects and no verification
claims. GAME_TAPS_ENABLED remains False. Offline/advisory only.
No private fixtures. No gameplay taps.
"""

import unittest
import main
from accessibility_utils import normalize_accessible_ids


class AdditionalAccessibilityUtilsEdgeCases(unittest.TestCase):
    def test_rejects_bad_items(self):
        for bad in (True, False, 1.5, None, [], {}, (1, 2), object(), b"id"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises((TypeError, ValueError)):
                    normalize_accessible_ids([bad])

        for empty in ("", "   ", "\t"):
            with self.subTest(empty=repr(empty)):
                with self.assertRaises(ValueError):
                    normalize_accessible_ids([empty])

    def test_rejects_bad_containers(self):
        for bad in (True, 42, 1.5, "str", b"bytes", {"a": 1}, object()):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises((TypeError, ValueError)):
                    normalize_accessible_ids(bad)

    def test_valid_path_and_safety(self):
        result = normalize_accessible_ids(["s1", "s2", 42])
        self.assertEqual(result, {"s1", "s2", "42"})
        self.assertIsInstance(result, set)
        self.assertEqual(normalize_accessible_ids(None), set())
        self.assertEqual(normalize_accessible_ids([]), set())
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

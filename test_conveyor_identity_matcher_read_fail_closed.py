#!/usr/bin/env python3
"""Synthetic offline regression for conveyor_identity_matcher.read fail-closed.

Confirms non-string names raise TypeError before any Path construction or
filesystem access. No private fixtures or gameplay taps.
"""

import unittest

import conveyor_identity_matcher


class ConveyorIdentityMatcherReadFailClosedTests(unittest.TestCase):
    def test_non_string_name_raises_type_error_before_filesystem(self):
        for bad in (123, 1.5, True, False, None, [], {}, object(), b"name"):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    conveyor_identity_matcher.read(bad)
                self.assertIn("name must be a string", str(cm.exception))

    def test_empty_string_does_not_raise_type_error(self):
        # Empty string is a valid type; filesystem behaviour is not asserted here.
        # We only confirm the type gate does not reject strings.
        # (Actual load requires fixtures; we only verify early rejects.)
        try:
            conveyor_identity_matcher.read("")
        except TypeError as exc:
            self.fail(f"empty string should not raise TypeError: {exc}")
        except (OSError, ValueError, FileNotFoundError):
            pass  # expected once type check passes


if __name__ == "__main__":
    unittest.main()

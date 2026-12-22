#!/usr/bin/env python3
"""Additional edge-case regressions for capture_provenance helpers.

Fail-closed TypeError/ValueError on non-string non-None timestamps and session IDs.
parse_exif_capture_time returns None on non-dict, missing/invalid raw or offset,
out-of-range offsets, malformed datetime strings. Pure synthetic valid paths
produce expected aware ISO timestamps or None without side effects or verification
claims. GAME_TAPS_ENABLED remains False. Offline/advisory only.
No private fixtures. No gameplay taps.
"""

import unittest
from capture_provenance import (
    parse_exif_capture_time,
    parse_aware_capture_timestamp,
    validate_capture_session_id,
)
import main


class AdditionalCaptureProvenanceEdgeCases(unittest.TestCase):
    def test_parse_exif_returns_none_on_non_dict_and_malformed(self):
        for bad in (None, [], "str", 1, True, 1.5, b"bytes"):
            with self.subTest(bad=repr(bad)):
                self.assertIsNone(parse_exif_capture_time(bad))

        # Missing keys
        self.assertIsNone(parse_exif_capture_time({}))
        self.assertIsNone(parse_exif_capture_time({36867: "2026:11:23 12:30:00"}))
        self.assertIsNone(parse_exif_capture_time({36881: "+03:00"}))

        # Non-string raw or offset
        self.assertIsNone(parse_exif_capture_time({36867: 123, 36881: "+03:00"}))
        self.assertIsNone(parse_exif_capture_time({36867: "2026:11:23 12:30:00", 36881: 3}))
        self.assertIsNone(parse_exif_capture_time({36867: True, 36881: "+03:00"}))

        # Bad datetime format
        self.assertIsNone(parse_exif_capture_time({
            36867: "2026-11-23 12:30:00",
            36881: "+03:00",
        }))
        self.assertIsNone(parse_exif_capture_time({
            36867: "yesterday",
            36881: "+03:00",
        }))

        # Bad offset formats (note: .strip() is applied, so leading/trailing space is accepted)
        for bad_offset in ("+3:00", "03:00", "+03", "+03:0", "UTC", "+15:00", "+14:01", "-14:01", "+00:60"):
            with self.subTest(offset=bad_offset):
                self.assertIsNone(parse_exif_capture_time({
                    36867: "2026:11:23 12:30:00",
                    36881: bad_offset,
                }))

        # Valid edge offsets
        result = parse_exif_capture_time({
            36867: "2026:11:23 12:30:00",
            36881: "+14:00",
        })
        self.assertEqual(result, "2026-11-23T12:30:00+14:00")
        result = parse_exif_capture_time({
            36867: "2026:11:23 12:30:00",
            36881: "-12:00",
        })
        self.assertEqual(result, "2026-11-23T12:30:00-12:00")
        # Also accepts tag 306
        result = parse_exif_capture_time({
            306: "2026:11:23 12:30:00",
            36881: "+00:00",
        })
        self.assertEqual(result, "2026-11-23T12:30:00+00:00")

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_parse_aware_timestamp_edge_cases(self):
        # None
        self.assertIsNone(parse_aware_capture_timestamp(None))

        # Whitespace / empty
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("")
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("   ")
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("\t")

        # Zulu accepted
        self.assertEqual(
            parse_aware_capture_timestamp("2026-11-23T12:30:00Z"),
            "2026-11-23T12:30:00+00:00",
        )
        # With fractional seconds
        self.assertEqual(
            parse_aware_capture_timestamp("2026-11-23T12:30:00.123+03:00"),
            "2026-11-23T12:30:00.123000+03:00",
        )
        # Negative offset
        self.assertEqual(
            parse_aware_capture_timestamp("2026-11-23T12:30:00-05:00"),
            "2026-11-23T12:30:00-05:00",
        )

        # Invalid
        for bad in ("2026-13-23T12:30:00+00:00", "not-a-date", "2026-11-23T12:30:00+25:00"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    parse_aware_capture_timestamp(bad)

        # Non-string non-None already covered elsewhere; reconfirm
        with self.assertRaises(TypeError):
            parse_aware_capture_timestamp(False)
        with self.assertRaises(TypeError):
            parse_aware_capture_timestamp(0)

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_validate_session_id_edge_cases(self):
        # None
        self.assertIsNone(validate_capture_session_id(None))

        # Valid boundary lengths
        self.assertEqual(validate_capture_session_id("A"), "A")
        long_id = "A" + "b" * 127
        self.assertEqual(validate_capture_session_id(long_id), long_id)
        too_long = "A" + "b" * 128
        with self.assertRaises(ValueError):
            validate_capture_session_id(too_long)

        # Starts with non-alnum
        with self.assertRaises(ValueError):
            validate_capture_session_id("-invalid")
        with self.assertRaises(ValueError):
            validate_capture_session_id(".invalid")
        with self.assertRaises(ValueError):
            validate_capture_session_id("")

        # Invalid characters
        for bad in ("has space", "has/slash", "has@at", "has#hash", "unicode-é"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_capture_session_id(bad)

        # Allowed punctuation
        self.assertEqual(validate_capture_session_id("a.b_c-d:e"), "a.b_c-d:e")

        # Non-string non-None
        with self.assertRaises(TypeError):
            validate_capture_session_id(True)
        with self.assertRaises(TypeError):
            validate_capture_session_id(123)

        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

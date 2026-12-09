import unittest

from capture_provenance import (
    parse_exif_capture_time,
    validate_capture_session_id,
)


class CaptureProvenanceTests(unittest.TestCase):
    def test_exif_time_with_offset_becomes_aware_iso_timestamp(self):
        result = parse_exif_capture_time({
            36867: "2026:11:23 12:30:00",
            36881: "+03:00",
        })
        self.assertEqual(result, "2026-11-23T12:30:00+03:00")

    def test_exif_time_without_offset_is_not_claimed_as_absolute(self):
        self.assertIsNone(parse_exif_capture_time({
            36867: "2026:11:23 12:30:00",
        }))

    def test_invalid_exif_offset_is_rejected(self):
        self.assertIsNone(parse_exif_capture_time({
            36867: "2026:11:23 12:30:00",
            36881: "+18:00",
        }))

    def test_explicit_capture_timestamp_with_offset_is_accepted(self):
        from capture_provenance import parse_aware_capture_timestamp
        self.assertEqual(
            parse_aware_capture_timestamp("2026-11-23T12:30:00+03:00"),
            "2026-11-23T12:30:00+03:00",
        )

    def test_explicit_capture_timestamp_without_offset_is_rejected(self):
        from capture_provenance import parse_aware_capture_timestamp
        with self.assertRaisesRegex(ValueError, "UTC offset"):
            parse_aware_capture_timestamp("2026-11-23T12:30:00")

    def test_invalid_explicit_capture_timestamp_is_rejected(self):
        from capture_provenance import parse_aware_capture_timestamp
        with self.assertRaisesRegex(ValueError, "Invalid capture timestamp"):
            parse_aware_capture_timestamp("yesterday")

    def test_explicit_capture_session_id_is_preserved(self):
        self.assertEqual(
            validate_capture_session_id("session-2026-11-23-A"),
            "session-2026-11-23-A",
        )

    def test_malformed_capture_session_id_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_capture_session_id("invalid session id")

    def test_missing_capture_session_is_not_invented(self):
        self.assertIsNone(validate_capture_session_id(None))


    def test_non_string_capture_timestamp_raises_type_error(self):
        from capture_provenance import parse_aware_capture_timestamp
        for bad in (123, 12.3, True, False, [], {}, b"bytes"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    parse_aware_capture_timestamp(bad)

    def test_non_string_capture_session_id_raises_type_error(self):
        for bad in (123, 12.3, True, False, [], {}, b"bytes"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    validate_capture_session_id(bad)


    def test_parse_aware_capture_timestamp_rejects_non_string_non_none(self):
        """Non-string, non-None timestamps must raise TypeError (fail-closed)."""
        from capture_provenance import parse_aware_capture_timestamp
        with self.assertRaises(TypeError):
            parse_aware_capture_timestamp(123)
        with self.assertRaises(TypeError):
            parse_aware_capture_timestamp(True)
        with self.assertRaises(TypeError):
            parse_aware_capture_timestamp([])

    def test_parse_aware_capture_timestamp_rejects_empty_or_whitespace(self):
        """Empty or whitespace-only timestamps raise ValueError."""
        from capture_provenance import parse_aware_capture_timestamp
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("")
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("   ")
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("\t")

    def test_validate_capture_session_id_rejects_invalid_types_and_formats(self):
        """Session IDs that are not None or valid strings raise TypeError or ValueError."""
        from capture_provenance import validate_capture_session_id
        with self.assertRaises(TypeError):
            validate_capture_session_id(42)
        with self.assertRaises(TypeError):
            validate_capture_session_id(True)
        with self.assertRaises(ValueError):
            validate_capture_session_id("")  # empty not allowed by regex
        with self.assertRaises(ValueError):
            validate_capture_session_id(" invalid")  # space
        with self.assertRaises(ValueError):
            validate_capture_session_id("-starts-with-dash")  # must start alphanumeric
        # Valid short one is accepted
        self.assertEqual(validate_capture_session_id("A"), "A")
        # None is allowed
        self.assertIsNone(validate_capture_session_id(None))

if __name__ == "__main__":
    unittest.main()

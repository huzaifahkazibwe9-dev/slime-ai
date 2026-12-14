#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for capture_provenance helpers.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from capture_provenance import (
    parse_exif_capture_time,
    parse_aware_capture_timestamp,
    validate_capture_session_id,
)
from occupancy_mask import build_occupancy_mask
import main


class CaptureProvenanceAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.occupancy_board = [
            ["red", "blue"],
            ["green", "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_valid_provenance_advisory_chain(self):
        # EXIF with explicit UTC offset produces an aware ISO timestamp
        iso = parse_exif_capture_time({
            36867: "2026:12:14 10:15:00",
            36881: "+00:00",
        })
        self.assertEqual(iso, "2026-12-14T10:15:00+00:00")

        # Explicit capture timestamp with offset is accepted
        aware = parse_aware_capture_timestamp("2026-12-14T10:15:00+00:00")
        self.assertEqual(aware, "2026-12-14T10:15:00+00:00")

        # Explicit session id is preserved, never invented
        session = validate_capture_session_id("session-offline-2026-12-14")
        self.assertEqual(session, "session-offline-2026-12-14")
        self.assertIsNone(validate_capture_session_id(None))

        # Chain to occupancy_mask on independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 2)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        # EXIF without offset is not claimed as absolute (returns None)
        self.assertIsNone(parse_exif_capture_time({
            36867: "2026:12:14 10:15:00",
        }))
        self.assertIsNone(parse_exif_capture_time({
            36867: "2026:12:14 10:15:00",
            36881: "+18:00",  # invalid offset hours
        }))
        self.assertIsNone(parse_exif_capture_time(None))
        self.assertIsNone(parse_exif_capture_time("not-a-dict"))

        # Aware timestamp: TypeError / ValueError on bad values
        with self.assertRaises(TypeError):
            parse_aware_capture_timestamp(123)
        with self.assertRaises(TypeError):
            parse_aware_capture_timestamp(True)
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("")
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("   ")
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("not-a-timestamp")
        with self.assertRaises(ValueError):
            parse_aware_capture_timestamp("2026-12-14T10:15:00")  # no offset

        # Session id: TypeError / ValueError on bad values
        with self.assertRaises(TypeError):
            validate_capture_session_id(42)
        with self.assertRaises(TypeError):
            validate_capture_session_id(["list"])
        with self.assertRaises(ValueError):
            validate_capture_session_id("has spaces")
        with self.assertRaises(ValueError):
            validate_capture_session_id("")
        with self.assertRaises(ValueError):
            validate_capture_session_id("-leading-dash")


if __name__ == "__main__":
    unittest.main()

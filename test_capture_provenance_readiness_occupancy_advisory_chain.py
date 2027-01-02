#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining capture_provenance helpers
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
capture provenance parsing remains advisory (no gameplay verification claimed),
readiness diagnostic-only, occupancy provisional, inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from capture_provenance import (
    parse_exif_capture_time,
    parse_aware_capture_timestamp,
    validate_capture_session_id,
)
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-capture-provenance-1",
        color="red",
        ammo=3,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class CaptureProvenanceReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.exif = {
            36867: "2026:12:19 01:15:00",
            36881: "+03:00",
        }
        self.original_exif = copy.deepcopy(self.exif)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain provenance parsing -> readiness -> occupancy on pure synthetic data."""
        # 1. Provenance helpers remain advisory (pure validation, no gameplay claims)
        iso = parse_exif_capture_time(self.exif)
        self.assertIsInstance(iso, str)
        self.assertIn("+03:00", iso)

        aware = parse_aware_capture_timestamp("2026-12-19T01:15:00+03:00")
        self.assertIsInstance(aware, str)
        self.assertTrue(aware.endswith("+03:00") or "+03:00" in aware)

        session = validate_capture_session_id("offline-synth-session-2026-12-19")
        self.assertEqual(session, "offline-synth-session-2026-12-19")
        self.assertIsNone(validate_capture_session_id(None))

        # EXIF dict not mutated
        self.assertEqual(self.exif, self.original_exif)

        # 2. Chain to diagnostic readiness (empty evidence dicts)
        readiness = assess(
            self.state,
            {},  # audit
            {},  # calibration
            {},  # identity
            {},  # firing
        )
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # State still not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertFalse(self.state.colour_mappings_verified)

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 35)
        self.assertIn("mask", occupancy)
        self.assertIn("foreground_counts", occupancy)

        # Board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            parse_aware_capture_timestamp(123)
        with self.assertRaises((TypeError, ValueError)):
            parse_aware_capture_timestamp("")
        with self.assertRaises((TypeError, ValueError)):
            parse_aware_capture_timestamp("2026-12-19T01:15:00")  # missing offset
        with self.assertRaises((TypeError, ValueError)):
            validate_capture_session_id(42)
        with self.assertRaises((TypeError, ValueError)):
            validate_capture_session_id("bad session with spaces!")
        with self.assertRaises((TypeError, ValueError)):
            validate_capture_session_id("")  # empty not allowed by regex

        # Non-dict EXIF is treated as absent (returns None), not an exception
        self.assertIsNone(parse_exif_capture_time(None))
        self.assertIsNone(parse_exif_capture_time("not a dict"))

        # Readiness and occupancy still fail closed on bad inputs
        with self.assertRaises((TypeError, ValueError)):
            assess("not a state", {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not a board")


if __name__ == "__main__":
    unittest.main()

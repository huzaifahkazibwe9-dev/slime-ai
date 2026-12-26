#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining shooter_loader.load_shooters
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data written to a temporary file.
Does not enable gameplay taps, does not invent human labels, and does not
depend on private Level 39 fixtures. Confirms load_shooters remains advisory
(accessible remains False; no gameplay verification claimed), readiness
diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed on malformed inputs (type mismatches and
invalid payloads rejected before side effects). No private fixtures or
device interaction.

Offline/advisory scope only.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from shooter_loader import load_shooters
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


def _make_synthetic_state(board):
    """Minimal valid 35x35 GameState for advisory chaining."""
    shooter = Shooter(
        id="synth-shooter-loader-1",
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


class ShooterLoaderReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.state = _make_synthetic_state(self.board)
        self.occupancy_board = [
            ["red", None],
            [None, "blue"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def _write_synthetic(self, payload):
        directory = tempfile.TemporaryDirectory()
        path = Path(directory.name) / "detection.json"
        path.write_text(json.dumps(payload))
        return directory, path

    def test_synthetic_shooter_loader_remains_advisory_and_chains(self):
        """Chain load_shooters to readiness to occupancy on pure synthetic data.

        Confirms load_shooters remains advisory (accessible=False; no gameplay
        flags claimed), readiness diagnostic-only, occupancy provisional,
        inputs not mutated, GAME_TAPS_ENABLED remains False.
        """
        payload = {
            "visible_shooters": [
                {
                    "id": "s1",
                    "color": {"name": "red"},
                    "ammo": 3,
                    "sample_quality": {"status": "DISTINCT_SAMPLE"},
                },
                {
                    "id": "s2",
                    "color": {"name": "blue"},
                    "ammo": 2,
                    "sample_quality": {"status": "DISTINCT_SAMPLE"},
                },
            ],
            "bonded_groups": [["s1", "s2"]],
        }
        directory, path = self._write_synthetic(payload)
        try:
            # 1. Shooter loading (advisory)
            shooters = load_shooters(path)
            self.assertEqual(set(shooters), {"s1", "s2"})
            for shooter in shooters.values():
                self.assertFalse(shooter.accessible)
                self.assertFalse(getattr(shooter, "game_taps_enabled", False))
                self.assertFalse(getattr(shooter, "gameplay_verified", False))
            self.assertEqual(shooters["s1"].bonded_ids, ["s2"])
            self.assertEqual(shooters["s2"].bonded_ids, ["s1"])
        finally:
            directory.cleanup()

        # 2. Readiness (diagnostic-only)
        readiness = assess(
            self.state,
            audit={"status": "ok"},
            calibration={"status": "provisional"},
            identity={"status": "unverified"},
            firing={"status": "advisory"},
        )
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        # State board not mutated by assess
        self.assertEqual(self.state.board, self.original_board)

        # 3. Occupancy mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs
        before any side effects beyond type checks.
        """
        with self.assertRaises(TypeError):
            load_shooters(None)
        with self.assertRaises(TypeError):
            load_shooters(42)
        with self.assertRaises(TypeError):
            load_shooters(True)

        # Malformed JSON object / missing fields
        bad_payloads = [
            [],
            {"visible_shooters": "not-a-list"},
            {"visible_shooters": [{}]},  # missing id
            {
                "visible_shooters": [
                    {"id": "s1", "color": {"name": "red"}, "ammo": 1}
                ],
                "bonded_groups": [["s1"]],  # group too small
            },
        ]
        for payload in bad_payloads:
            with self.subTest(payload=payload):
                directory, path = self._write_synthetic(payload)
                try:
                    with self.assertRaises((TypeError, ValueError)):
                        load_shooters(path)
                finally:
                    directory.cleanup()

        # Readiness and occupancy also fail closed
        with self.assertRaises(TypeError):
            assess(None, {}, {}, {}, {})
        with self.assertRaises(TypeError):
            build_occupancy_mask(None)
        with self.assertRaises(ValueError):
            build_occupancy_mask([])

        # Safety still holds after rejections
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

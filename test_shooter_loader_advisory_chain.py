#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for shooter_loader.

Uses only in-memory synthetic data written to a temporary file.
Does not enable gameplay taps and does not depend on private Level 39 fixtures.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from shooter_loader import load_shooters
from occupancy_mask import build_occupancy_mask
import main


class ShooterLoaderAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.occupancy_board = [["red", None], [None, "blue"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def _write_synthetic(self, payload):
        directory = tempfile.TemporaryDirectory()
        path = Path(directory.name) / "detection.json"
        path.write_text(json.dumps(payload))
        return directory, path

    def test_synthetic_shooter_loader_advisory_chain(self):
        """Extend synthetic offline pipeline with load_shooters chained to
        occupancy_mask on pure in-memory synthetic data (tempfile only).
        Confirms advisory shooters with accessible remaining False,
        no gameplay flags claimed, inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on malformed inputs.
        No private fixtures. Offline/advisory only.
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

        # Chain to occupancy_mask on a synthetic board (provisional)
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

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed detection payloads
        and non-path inputs before any filesystem access beyond the type check.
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

        # Safety still holds after rejections
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

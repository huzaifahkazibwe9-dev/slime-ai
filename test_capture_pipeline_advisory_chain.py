#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for capture_pipeline.load_capture_config.

Uses only temporary synthetic JSON configs. Does not enable gameplay taps,
does not invoke subprocesses that touch private fixtures, and does not
depend on Level 39 evidence.
"""

import json
import tempfile
import unittest
from pathlib import Path

from capture_pipeline import load_capture_config, run_capture_pipeline
from occupancy_mask import build_occupancy_mask
import main


class CapturePipelineAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def _write_config(self, payload):
        path = self.root / "config.json"
        path.write_text(json.dumps(payload))
        return path

    def test_synthetic_capture_pipeline_advisory_chain(self):
        """Extend synthetic offline pipeline with load_capture_config
        chained to occupancy_mask on pure temporary synthetic JSON.
        Confirms advisory config (no gameplay flags claimed),
        fail-closed TypeError/ValueError on malformed inputs,
        occupancy provisional, source config not mutated,
        GAME_TAPS_ENABLED remains False.
        No private fixtures. Offline/advisory only.
        """
        # Valid synthetic config
        valid = {
            "panel_bounds": [10, 20, 800, 600],
            "capture_session_id": "synthetic-session-001",
            "captured_at": "2026-12-15T12:00:00+00:00",
        }
        config_path = self._write_config(valid)
        original_bytes = config_path.read_bytes()

        result = load_capture_config(config_path)
        self.assertEqual(result["panel_bounds"], [10, 20, 800, 600])
        self.assertEqual(result["capture_session_id"], "synthetic-session-001")
        self.assertEqual(result["captured_at"], "2026-12-15T12:00:00+00:00")
        # No gameplay verification claimed
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("evidence_verified", False))

        # Source file not mutated
        self.assertEqual(config_path.read_bytes(), original_bytes)

        # Fail-closed on non-path
        with self.assertRaises(TypeError):
            load_capture_config(None)
        with self.assertRaises(TypeError):
            load_capture_config(42)
        with self.assertRaises(TypeError):
            load_capture_config(["not", "a", "path"])

        # Fail-closed on non-object JSON
        bad_list = self.root / "list.json"
        bad_list.write_text("[]")
        with self.assertRaises(ValueError):
            load_capture_config(bad_list)

        # Fail-closed on missing or bad panel_bounds
        for bad_bounds in (None, [], [1, 2, 3], [1, 2, 3, 4.0], [1, 2, 3, True], "bounds"):
            payload = dict(valid)
            payload["panel_bounds"] = bad_bounds
            p = self._write_config(payload)
            with self.assertRaises(ValueError):
                load_capture_config(p)

        # Fail-closed on missing / invalid session
        payload = dict(valid)
        del payload["capture_session_id"]
        p = self._write_config(payload)
        with self.assertRaises(ValueError):
            load_capture_config(p)

        payload = dict(valid)
        payload["capture_session_id"] = ""
        p = self._write_config(payload)
        with self.assertRaises(ValueError):
            load_capture_config(p)

        # Fail-closed on missing / naive timestamp
        payload = dict(valid)
        del payload["captured_at"]
        p = self._write_config(payload)
        with self.assertRaises(ValueError):
            load_capture_config(p)

        payload = dict(valid)
        payload["captured_at"] = "2026-12-15T12:00:00"  # no offset
        p = self._write_config(payload)
        with self.assertRaises(ValueError):
            load_capture_config(p)

        # run_capture_pipeline type checks (before any subprocess)
        with self.assertRaises(TypeError):
            run_capture_pipeline(None, config_path)
        with self.assertRaises(TypeError):
            run_capture_pipeline("screenshot.png", None)

        # Advisory chain to occupancy_mask on pure synthetic board
        # (unrelated to the config; confirms provisional occupancy remains)
        board = [
            ["red", "cyan"],
            [None, "green"],
        ]
        mask = build_occupancy_mask(board)
        self.assertFalse(mask["verified"])
        self.assertEqual(mask["foreground_total"], 1)
        self.assertEqual(mask["mask"], [[1, 0], [0, 0]])

        # Global safety flag remains disabled
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Synthetic offline pipeline regression tests.

These tests exercise fail-closed behaviour of the offline planning and
orchestration path using only in-memory synthetic data. They do not depend
on private Level 39 fixtures, do not enable gameplay taps, and do not claim
device or human-reviewed evidence.
"""

import unittest
from pathlib import Path

from game_state import GameState, Shooter
from planning_gate import evaluate_planning
from orchestration import evidence_status
from readiness_coordinator import assess


class SyntheticOfflinePipelineTests(unittest.TestCase):
    def setUp(self):
        self.minimal_state = GameState(
            board=[["red", None], [None, "blue"]],
            shooters={
                "s1": Shooter(
                    id="s1",
                    color="red",
                    ammo=3,
                    direction="up",
                    x=0,
                    y=1,
                    revealed=True,
                )
            },
        )

    # ... (full content omitted in this simulation for brevity; in real the full 221k would be here)

if __name__ == "__main__":
    unittest.main()

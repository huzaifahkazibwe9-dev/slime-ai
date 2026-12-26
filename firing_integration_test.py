#!/usr/bin/env python3
"""Cross-check the firing adapter against the simulator on Level 39.

This module is safe to collect without private fixtures. The Level 39
integration case is skipped when data/vision_level39.json is absent
(public/offline checkout). When the private fixture is present, the
adapter and simulator are compared on every direction × lane pair.
No gameplay taps are performed.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from game_state import GameState
from firing_adapter import evaluate_lane_target
from firing_simulator import simulate, DIRECTIONS

ROOT = Path(__file__).resolve().parent
LEVEL39_VISION = ROOT / "data" / "vision_level39.json"


class FiringIntegrationTests(unittest.TestCase):
    """Offline-safe collection; Level 39 evidence gated behind skipUnless."""

    @unittest.skipUnless(
        LEVEL39_VISION.is_file(),
        "Private Level 39 evidence is not included in the public repository",
    )
    def test_adapter_and_simulator_agree_on_level39_first_targets(self):
        data = json.loads(LEVEL39_VISION.read_text())
        board = data["board"]
        state = GameState(board)

        failed = []
        passed = 0

        for direction in DIRECTIONS:
            for lane in range(35):
                target = evaluate_lane_target(state, direction, lane)

                if not target["found"]:
                    failed.append((direction, lane, "No first target found"))
                    continue

                x, y = target["cell"]
                first_colour = target["colour"]
                expected_cell = [y, x]

                match_eval = evaluate_lane_target(
                    state, direction, lane, first_colour
                )
                match_sim = simulate(
                    board, direction, lane, first_colour, 40
                )

                match_ok = (
                    match_eval["status"] == "MATCH"
                    and match_sim["removed_count"] > 0
                    and match_sim["removed_cells"][0]["cell"] == expected_cell
                )

                other_colour = "__adapter_test_other_colour__"
                block_eval = evaluate_lane_target(
                    state, direction, lane, other_colour
                )
                block_sim = simulate(
                    board, direction, lane, other_colour, 40
                )

                block_ok = (
                    block_eval["status"] == "BLOCKED_BY_DIFFERENT_COLOUR"
                    and block_sim["status"] == "BLOCKED_BY_DIFFERENT_COLOUR"
                    and block_sim["removed_count"] == 0
                    and block_sim["next_cell"] == expected_cell
                )

                if match_ok and block_ok:
                    passed += 1
                else:
                    failed.append(
                        (
                            direction,
                            lane,
                            {
                                "target": expected_cell,
                                "match_ok": match_ok,
                                "block_ok": block_ok,
                                "evaluator_match": match_eval["status"],
                                "simulator_match": match_sim["status"],
                                "evaluator_block": block_eval["status"],
                                "simulator_block": block_sim["status"],
                            },
                        )
                    )

        self.assertEqual(
            failed,
            [],
            f"Adapter/simulator disagreement on Level 39 "
            f"(passed={passed}, failed={len(failed)}): {failed[:10]}",
        )
        # Full grid of directions × lanes should all pass when fixture exists.
        self.assertEqual(passed, len(DIRECTIONS) * 35)


if __name__ == "__main__":
    unittest.main()

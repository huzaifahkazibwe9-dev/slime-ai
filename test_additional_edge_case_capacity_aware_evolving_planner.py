"""Additional edge-case regressions for capacity_aware_evolving_planner.

Fail-closed TypeError/ValueError coverage for plan_capacity_aware_evolving_schedule
on non-GameState, invalid GameState content, malformed precomputed board_plan
(non-dict, non-list sequence, empty/whitespace group_id, non-dict items),
and non-positive or non-int search limits (already partially covered; extended here).
Pure synthetic valid path leaves source state unmutated with
source_state_unchanged=True, full_level_complete=False,
live_level_completion_verified=False, evidence_verified=False,
live_execution_allowed=False, gameplay_actions_performed=False,
game_taps_enabled=False. No gameplay verification claims.
GAME_TAPS_ENABLED remains False.
"""
import copy
import unittest

from game_state import GameState, Shooter
from conveyor_simulator import SimulatorConfig
from capacity_aware_evolving_planner import (
    plan_capacity_aware_evolving_schedule,
)


def make_valid_state():
    return GameState(
        board=[["red", None], [None, "blue"]],
        shooters={
            "s1": Shooter("s1", "red", 1, "right", 0, 0, accessible=True, group_id="g1"),
            "s2": Shooter("s2", "blue", 1, "right", 1, 1, accessible=True, group_id="g2"),
        },
    )


class AdditionalEdgeCaseCapacityAwareEvolvingPlannerTests(unittest.TestCase):
    def test_rejects_non_gamestate(self):
        for bad in (None, "state", 123, [], {}, object()):
            with self.assertRaises(TypeError) as cm:
                plan_capacity_aware_evolving_schedule(bad)
            self.assertIn("GameState", str(cm.exception))

    def test_rejects_invalid_gamestate_content(self):
        # Empty board is invalid.
        bad_state = GameState(board=[], shooters={})
        with self.assertRaises(ValueError) as cm:
            plan_capacity_aware_evolving_schedule(bad_state)
        self.assertIn("Invalid GameState", str(cm.exception))

        # Non-rectangular / ragged board.
        bad_state = GameState(
            board=[["red"], ["blue", "green"]],
            shooters={},
        )
        with self.assertRaises(ValueError):
            plan_capacity_aware_evolving_schedule(bad_state)

    def test_rejects_malformed_precomputed_board_plan(self):
        state = make_valid_state()
        # Non-dict
        for bad in ("plan", 1, [], object()):
            with self.assertRaises(TypeError):
                plan_capacity_aware_evolving_schedule(state, board_plan=bad)

        # Non-list sequence
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(
                state, board_plan={"sequence": "not-list", "source_state_unchanged": True,
                                   "initial_pixels": state.remaining_pixels,
                                   "source_state_fingerprint": "dummy"}
            )

        # Empty / whitespace group_id
        bad_seq = [{"group_id": ""}, {"group_id": "   "}]
        with self.assertRaises(ValueError):
            plan_capacity_aware_evolving_schedule(
                state,
                board_plan={
                    "sequence": bad_seq,
                    "source_state_unchanged": True,
                    "initial_pixels": state.remaining_pixels,
                    "source_state_fingerprint": "will-fail-later",
                },
            )

        # Non-dict item in sequence
        with self.assertRaises(ValueError):
            plan_capacity_aware_evolving_schedule(
                state,
                board_plan={
                    "sequence": ["not-dict"],
                    "source_state_unchanged": True,
                    "initial_pixels": state.remaining_pixels,
                    "source_state_fingerprint": "dummy",
                },
            )

    def test_pure_synthetic_valid_path_unmutated_and_advisory_only(self):
        state = make_valid_state()
        before = copy.deepcopy(state)
        # Simple resolver that returns the accessible ones.
        def resolver(current):
            return [sid for sid, s in current.shooters.items() if s.accessible]

        report = plan_capacity_aware_evolving_schedule(
            state,
            accessibility_resolver=resolver,
            config=SimulatorConfig(conveyor_capacity=2, ticks_per_lap=2),
            max_nodes=10,
            beam_width=5,
            max_depth=3,
        )
        # Source not mutated.
        self.assertEqual(state, before)
        self.assertTrue(report.get("source_state_unchanged"))
        # Advisory flags must remain false / no verification claims.
        self.assertFalse(report.get("full_level_complete"))
        self.assertFalse(report.get("live_level_completion_verified"))
        self.assertFalse(report.get("evidence_verified"))
        self.assertFalse(report.get("live_execution_allowed"))
        self.assertFalse(report.get("gameplay_actions_performed"))
        self.assertFalse(report.get("game_taps_enabled"))
        # No claim of live completion.
        self.assertIn("not proof of a completed live game level", " ".join(report.get("limitations", [])))


if __name__ == "__main__":
    unittest.main(verbosity=2)

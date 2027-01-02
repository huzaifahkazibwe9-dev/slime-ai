#!/usr/bin/env python3
"""Synthetic offline end-to-end integration regression for multi-step tile removal.

Chains color_components.find_components, color_topology.analyze_board,
region_graph.build_region_graph, dynamic_board_simulator.simulate_dynamic_board
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask on pure
in-memory synthetic data with deliberate multi-step matching removals.

Confirms all stages remain advisory (no gameplay_verified, live_execution,
game_taps_enabled, or verified occupancy claims), readiness diagnostic-only,
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed
inputs. No private fixtures. Offline/advisory only.
"""

import copy
import unittest

from color_components import find_components
from color_topology import analyze_board
from region_graph import build_region_graph
from dynamic_board_simulator import simulate_dynamic_board
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_35x35_state_with_removable_pixels():
    """35x35 full board with a short matching lane for multi-step removal."""
    size = 35
    board = [["cyan"] * size for _ in range(size)]
    # Place a few matching red pixels in a straight lane for the shooter
    board[30][10] = "red"
    board[31][10] = "red"
    board[32][10] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(
        id="synth-multi-1",
        color="red",
        ammo=5,
        direction="down",
        x=10,
        y=29,
        accessible=True,
        revealed=True,
    )
    state.shooters[shooter.id] = shooter
    return state


class MultiStepRemovalIntegrationAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_35x35_state_with_removable_pixels()
        self.original_state = copy.deepcopy(self.state)
        self.board_copy = copy.deepcopy(self.state.board)

    def test_multi_step_removal_advisory_chain(self):
        """Full chain on synthetic data with multi-step removals remains advisory."""
        # 1. Component analysis (advisory structural)
        components = find_components(self.board_copy)
        self.assertIsInstance(components, dict)
        # Source board not mutated
        self.assertEqual(self.board_copy, self.original_state.board)

        # 2. Topology analysis
        topology = analyze_board(self.board_copy)
        self.assertIsInstance(topology, dict)
        self.assertFalse(topology.get("gameplay_verified", True))
        self.assertFalse(topology.get("pixel_removal_verified", True))
        self.assertFalse(topology.get("game_taps_enabled", True))

        # 3. Region graph
        region_graph = build_region_graph(self.board_copy)
        self.assertIsInstance(region_graph, dict)
        self.assertIn("region_count", region_graph)
        self.assertFalse(region_graph.get("gameplay_verified", True))

        # 4. Dynamic simulation with multi-step potential
        sim_report = simulate_dynamic_board(self.state, "synth-multi-1", max_shots=3)
        self.assertIsInstance(sim_report, dict)
        self.assertFalse(sim_report.get("gameplay_verified", True))
        self.assertFalse(sim_report.get("live_execution_allowed", True))
        self.assertFalse(sim_report.get("gameplay_actions_performed", True))
        self.assertFalse(sim_report.get("game_taps_enabled", True))
        self.assertTrue(sim_report.get("source_state_unchanged", False))
        self.assertGreaterEqual(sim_report.get("shots_attempted", 0), 0)
        # Source state not mutated
        self.assertEqual(self.state.board, self.original_state.board)

        # 5. Readiness (diagnostic only)
        readiness = assess(
            self.state,
            {},  # incomplete audit
            {},
            {},
            {"actual_firing_verified": False},
        )
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))

        # 6. Provisional occupancy
        occupancy = build_occupancy_mask(self.board_copy)
        self.assertFalse(occupancy.get("verified", True))
        self.assertEqual(occupancy.get("height"), 35)

        # Final safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertEqual(self.state.board, self.original_state.board)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed on bad inputs before side effects."""
        with self.assertRaises((TypeError, ValueError)):
            find_components(None)
        with self.assertRaises((TypeError, ValueError)):
            analyze_board(None)
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph(None)
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(None, "x")
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, "")
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()

import time
import unittest

from resource_manager import Mode, ResourceManager


class ResourceManagerTests(unittest.TestCase):
    def setUp(self):
        self.manager = ResourceManager()

    def test_starts_in_idle_with_taps_disabled(self):
        self.assertEqual(self.manager.mode, Mode.IDLE)
        self.assertFalse(self.manager.game_taps_enabled)
        status = self.manager.status()
        self.assertEqual(status["mode"], "IDLE")
        self.assertFalse(status["game_taps_enabled"])
        self.assertFalse(status["live_execution_allowed"])
        self.assertFalse(status["gameplay_verified"])
        self.assertFalse(status["background_loop"])
        self.assertFalse(status["timer_running"])

    def test_analyse_mode_allows_only_analyse(self):
        status = self.manager.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertTrue(self.manager.can_process("ANALYSE"))
        self.assertFalse(self.manager.can_process("PLAY"))
        self.assertFalse(self.manager.can_process("LEARN"))

    def test_learn_mode_allows_only_learn(self):
        status = self.manager.set_mode("LEARN")
        self.assertEqual(status["mode"], "LEARN")
        self.assertTrue(self.manager.can_process("LEARN"))
        self.assertFalse(self.manager.can_process("ANALYSE"))
        self.assertFalse(self.manager.can_process("PLAY"))

    def test_play_mode_blocked_while_taps_disabled(self):
        with self.assertRaises(PermissionError) as ctx:
            self.manager.set_mode("PLAY")
        self.assertIn("PLAY mode blocked", str(ctx.exception))
        self.assertEqual(self.manager.mode, Mode.IDLE)
        self.assertFalse(self.manager.game_taps_enabled)

    def test_unknown_mode_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            self.manager.set_mode("INVALID")
        self.assertIn("Unknown operating mode", str(ctx.exception))
        self.assertEqual(self.manager.mode, Mode.IDLE)

    def test_pause_blocks_processing_and_resume_returns_to_idle(self):
        self.manager.set_mode("ANALYSE")
        self.manager.pause()
        self.assertEqual(self.manager.mode, Mode.PAUSED)
        self.assertFalse(self.manager.can_process("ANALYSE"))
        self.assertFalse(self.manager.can_process("LEARN"))

        status = self.manager.resume()
        self.assertEqual(status["mode"], "IDLE")
        self.assertEqual(self.manager.mode, Mode.IDLE)

    def test_cannot_leave_paused_except_via_resume_to_idle(self):
        self.manager.pause()
        with self.assertRaises(RuntimeError) as ctx:
            self.manager.set_mode("ANALYSE")
        self.assertIn("Resume to IDLE", str(ctx.exception))
        self.assertEqual(self.manager.mode, Mode.PAUSED)

    def test_stop_returns_to_idle(self):
        self.manager.set_mode("LEARN")
        status = self.manager.stop()
        self.assertEqual(status["mode"], "IDLE")
        self.assertEqual(self.manager.mode, Mode.IDLE)

    def test_can_process_play_requires_both_mode_and_taps(self):
        # Even if mode were PLAY, taps must be enabled; they never are.
        self.assertFalse(self.manager.can_process("PLAY"))
        # Direct assignment is not the public API; safety is enforced in set_mode.
        self.manager.mode = Mode.PLAY
        self.assertFalse(self.manager.can_process("PLAY"))
        self.assertFalse(self.manager.game_taps_enabled)

    def test_case_insensitive_mode_and_task_names(self):
        self.manager.set_mode("analyse")
        self.assertEqual(self.manager.mode, Mode.ANALYSE)
        self.assertTrue(self.manager.can_process("analyse"))
        self.assertTrue(self.manager.can_process("ANALYSE"))

    def test_status_last_task_seconds_non_negative(self):
        self.manager.set_mode("ANALYSE")
        self.manager.stop()
        status = self.manager.status()
        self.assertGreaterEqual(status["last_task_seconds"], 0.0)

    def test_task_duration_recorded_on_stop_and_pause(self):
        self.manager.set_mode("ANALYSE")
        time.sleep(0.015)
        self.manager.stop()
        status_after_stop = self.manager.status()
        self.assertGreater(status_after_stop["last_task_seconds"], 0.0)

        self.manager.set_mode("LEARN")
        time.sleep(0.015)
        self.manager.pause()
        status_after_pause = self.manager.status()
        self.assertGreater(status_after_pause["last_task_seconds"], 0.0)
        self.assertEqual(self.manager.mode, Mode.PAUSED)

    def test_unknown_task_rejected_by_can_process(self):
        self.manager.set_mode("ANALYSE")
        self.assertFalse(self.manager.can_process("UNKNOWN"))
        self.assertFalse(self.manager.can_process(""))

    def test_set_mode_rejects_non_string_inputs(self):
        invalid_modes = [None, 1, 1.5, True, False, [], {}, object()]
        for invalid in invalid_modes:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError) as ctx:
                    self.manager.set_mode(invalid)
                self.assertIn("mode must be a string", str(ctx.exception))
                self.assertEqual(self.manager.mode, Mode.IDLE)

    def test_can_process_rejects_non_string_inputs(self):
        self.manager.set_mode("ANALYSE")
        invalid_tasks = [None, 1, 1.5, True, False, [], {}, object()]
        for invalid in invalid_tasks:
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError) as ctx:
                    self.manager.can_process(invalid)
                self.assertIn("task must be a string", str(ctx.exception))
                # Mode remains unchanged
                self.assertEqual(self.manager.mode, Mode.ANALYSE)

    def test_set_mode_rejects_empty_and_whitespace(self):
        for bad in ("", "   ", "\t", "\n"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError) as ctx:
                    self.manager.set_mode(bad)
                self.assertIn("Unknown operating mode", str(ctx.exception))
                self.assertEqual(self.manager.mode, Mode.IDLE)
                self.assertFalse(self.manager.game_taps_enabled)

    def test_can_process_treats_empty_and_whitespace_as_unknown(self):
        self.manager.set_mode("ANALYSE")
        for bad in ("", "   ", "\t", "unknown", "PLAY"):
            with self.subTest(bad=repr(bad)):
                self.assertFalse(self.manager.can_process(bad))
        # Mode and safety flags unchanged
        self.assertEqual(self.manager.mode, Mode.ANALYSE)
        self.assertFalse(self.manager.game_taps_enabled)
        status = self.manager.status()
        self.assertFalse(status["game_taps_enabled"])
        self.assertFalse(status["background_loop"])


if __name__ == "__main__":
    unittest.main()
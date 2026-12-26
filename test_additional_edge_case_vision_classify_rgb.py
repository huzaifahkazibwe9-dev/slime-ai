"""Additional edge-case regressions for vision.classify_rgb.

Pure in-memory RGB triples confirm advisory colour labels near documented thresholds.
Fail-closed TypeError/ValueError on malformed inputs. No private fixtures.
No gameplay verification flags exist or are claimed. GAME_TAPS_ENABLED remains False.
"""
import unittest

from vision import classify_rgb


class VisionClassifyRgbEdgeCaseTests(unittest.TestCase):
    def test_rejects_non_sequence(self):
        for bad in (None, 255, "red", {"r": 255}, True, object()):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    classify_rgb(bad)

    def test_rejects_wrong_length(self):
        for bad in ([], [255], [255, 0], [255, 0, 0, 0], (255,)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    classify_rgb(bad)

    def test_rejects_bool_channels(self):
        with self.assertRaises(TypeError):
            classify_rgb([True, 0, 0])
        with self.assertRaises(TypeError):
            classify_rgb([0, False, 0])
        with self.assertRaises(TypeError):
            classify_rgb([0, 0, True])

    def test_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            classify_rgb([float("nan"), 0, 0])
        with self.assertRaises(ValueError):
            classify_rgb([0, float("inf"), 0])
        with self.assertRaises(ValueError):
            classify_rgb([0, 0, float("-inf")])

    def test_rejects_non_numeric(self):
        with self.assertRaises(TypeError):
            classify_rgb(["255", 0, 0])
        with self.assertRaises(TypeError):
            classify_rgb([None, 0, 0])
        with self.assertRaises(TypeError):
            classify_rgb([0, object(), 0])

    def test_value_boundary_dark(self):
        # value < 0.22 -> dark; 56/255 ≈ 0.2196, 57/255 ≈ 0.2235
        self.assertEqual(classify_rgb((56, 56, 56)), "dark")
        self.assertEqual(classify_rgb((57, 57, 57)), "gray")
        self.assertEqual(classify_rgb((0, 0, 0)), "dark")
        self.assertEqual(classify_rgb((50, 50, 50)), "dark")

    def test_saturation_boundary_gray_white(self):
        # saturation < 0.18 and value > 0.72 -> white; else gray (when not dark)
        self.assertEqual(classify_rgb((184, 184, 184)), "white")  # val ≈ 0.722
        self.assertEqual(classify_rgb((180, 180, 180)), "gray")   # val ≈ 0.706
        self.assertEqual(classify_rgb((200, 200, 200)), "white")
        self.assertEqual(classify_rgb((100, 100, 100)), "gray")

    def test_hue_boundaries_red_orange_yellow(self):
        # degrees < 12 or >= 345 -> red; < 38 -> orange; < 68 -> yellow
        self.assertEqual(classify_rgb((255, 10, 10)), "red")      # ~2.4°
        self.assertEqual(classify_rgb((255, 50, 0)), "red")       # ~11.8°
        self.assertEqual(classify_rgb((255, 100, 0)), "orange")   # ~23.5°
        self.assertEqual(classify_rgb((255, 150, 0)), "orange")   # ~35.3°
        self.assertEqual(classify_rgb((255, 200, 0)), "yellow")   # ~47.1°
        self.assertEqual(classify_rgb((255, 0, 10)), "red")       # near 345+

    def test_hue_boundaries_green_cyan_blue_purple_pink(self):
        # < 165 green; < 205 cyan; < 260 blue; < 300 purple; else pink
        self.assertEqual(classify_rgb((0, 255, 0)), "green")      # 120°
        self.assertEqual(classify_rgb((0, 255, 100)), "green")    # ~143.5°
        self.assertEqual(classify_rgb((0, 255, 200)), "cyan")     # ~167.1°
        self.assertEqual(classify_rgb((0, 200, 255)), "cyan")     # ~192.9°
        self.assertEqual(classify_rgb((0, 100, 255)), "blue")     # ~216.5°
        self.assertEqual(classify_rgb((0, 0, 255)), "blue")       # 240°
        self.assertEqual(classify_rgb((100, 0, 255)), "purple")   # ~263.5°
        self.assertEqual(classify_rgb((200, 0, 255)), "purple")   # ~287.1°
        self.assertEqual(classify_rgb((255, 0, 200)), "pink")     # ~312.9°
        self.assertEqual(classify_rgb((255, 0, 100)), "pink")     # ~336.5°

    def test_pure_advisory_no_verification_flags(self):
        result = classify_rgb((255, 0, 0))
        self.assertEqual(result, "red")
        self.assertIsInstance(result, str)
        # No verification attributes can be attached to a plain str
        self.assertFalse(hasattr(result, "gameplay_verified"))
        self.assertFalse(hasattr(result, "game_taps_enabled"))

    def test_main_taps_still_disabled(self):
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()

import unittest
from conveyor_geometry import calculate_firing_geometry, DIRECTIONS


class ConveyorGeometryTests(unittest.TestCase):
    def setUp(self):
        self.image_size = (1080, 2220)
        self.board_bounds = (201, 431, 881, 1113)
        self.grid_size = (35, 35)

    def test_known_segments_return_expected_directions(self):
        for segment, expected in DIRECTIONS.items():
            result = calculate_firing_geometry(
                screen_center=(500, 500),
                segment=segment,
                image_size=self.image_size,
                board_bounds=self.board_bounds,
                grid_size=self.grid_size,
            )
            self.assertEqual(result["direction"], expected)
            self.assertEqual(result["segment"], segment)
            self.assertFalse(result["game_taps_enabled"])
            self.assertTrue(result["verified_direction"])

    def test_position_verified_flag_is_respected(self):
        unverified = calculate_firing_geometry(
            (500, 500), "bottom", self.image_size,
            position_verified=False,
        )
        verified = calculate_firing_geometry(
            (500, 500), "bottom", self.image_size,
            position_verified=True,
        )
        self.assertFalse(unverified["verified_screen_position"])
        self.assertTrue(verified["verified_screen_position"])
        self.assertFalse(unverified["game_taps_enabled"])
        self.assertFalse(verified["game_taps_enabled"])

    def test_unknown_segment_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            calculate_firing_geometry((500, 500), "diagonal", self.image_size)
        self.assertIn("Unknown conveyor segment", str(ctx.exception))

    def test_non_two_dimensional_coordinates_rejected(self):
        with self.assertRaises(TypeError):
            calculate_firing_geometry((500,), "bottom", self.image_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry((500, 500, 0), "bottom", self.image_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry("not-a-pair", "bottom", self.image_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry(None, "bottom", self.image_size)

    def test_invalid_types_rejected(self):
        with self.assertRaises(TypeError):
            calculate_firing_geometry((500, 500), 123, self.image_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry((500, "bad"), "bottom", self.image_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry((500, True), "bottom", self.image_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry((500, 500), "bottom", (1080, "bad"))
        with self.assertRaises(TypeError):
            calculate_firing_geometry(
                (500, 500), "bottom", self.image_size,
                board_bounds=(201, 431, "bad", 1113),
            )
        with self.assertRaises(TypeError):
            calculate_firing_geometry(
                (500, 500), "bottom", self.image_size,
                grid_size=(35, False),
            )

    def test_invalid_image_dimensions_rejected(self):
        with self.assertRaises(ValueError):
            calculate_firing_geometry((500, 500), "bottom", (0, 2220))
        with self.assertRaises(ValueError):
            calculate_firing_geometry((500, 500), "bottom", (1080, -1))

    def test_invalid_grid_dimensions_rejected(self):
        with self.assertRaises(ValueError):
            calculate_firing_geometry(
                (500, 500), "bottom", self.image_size,
                grid_size=(0, 35),
            )
        with self.assertRaises(ValueError):
            calculate_firing_geometry(
                (500, 500), "bottom", self.image_size,
                grid_size=(35, 0),
            )

    def test_first_board_cell_is_clamped_inside_grid(self):
        # Far outside the board on the bottom side should still produce a valid first cell
        result = calculate_firing_geometry(
            screen_center=(-1000, 3000),
            segment="bottom",
            image_size=self.image_size,
            board_bounds=self.board_bounds,
            grid_size=self.grid_size,
        )
        fx, fy = result["first_board_cell"]
        self.assertGreaterEqual(fx, 0)
        self.assertLess(fx, self.grid_size[0])
        self.assertGreaterEqual(fy, 0)
        self.assertLess(fy, self.grid_size[1])

    def test_safety_flags_always_disabled(self):
        result = calculate_firing_geometry(
            (540, 1110), "bottom", self.image_size
        )
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertIn("verified_direction", result)
        self.assertIn("verified_screen_position", result)


if __name__ == "__main__":
    unittest.main()


class ConveyorGeometryAdditionalFailClosedTests(unittest.TestCase):
    def setUp(self):
        self.image_size = (1080, 2220)
        self.board_bounds = (201, 431, 881, 1113)
        self.grid_size = (35, 35)

    def test_rejects_nan_inf_in_screen_center(self):
        for bad in [(float("nan"), 500), (500, float("inf")), (float("-inf"), 500)]:
            with self.subTest(bad=bad):
                with self.assertRaises((TypeError, ValueError)):
                    calculate_firing_geometry(bad, "bottom", self.image_size)

    def test_rejects_nan_inf_in_image_size(self):
        for bad in [(float("nan"), 2220), (1080, float("inf"))]:
            with self.subTest(bad=bad):
                with self.assertRaises((TypeError, ValueError)):
                    calculate_firing_geometry((500, 500), "bottom", bad)

    def test_rejects_bool_in_numeric_pairs(self):
        with self.assertRaises(TypeError):
            calculate_firing_geometry((True, 500), "bottom", self.image_size)
        with self.assertRaises(TypeError):
            calculate_firing_geometry((500, 500), "bottom", (True, 2220))

    def test_rejects_empty_string_segment(self):
        with self.assertRaises(ValueError):
            calculate_firing_geometry((500, 500), "", self.image_size)

    def test_rejects_none_segment(self):
        with self.assertRaises(TypeError):
            calculate_firing_geometry((500, 500), None, self.image_size)

    def test_safety_flags_remain_false_on_valid_path(self):
        result = calculate_firing_geometry(
            (540, 1110), "bottom", self.image_size, position_verified=True
        )
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])


class CalculateFiringGeometryReportTests(unittest.TestCase):
    def setUp(self):
        self.image_size = (1080, 2220)
        self.board_bounds = (201, 431, 881, 1113)
        self.grid_size = (35, 35)
        self.valid_center = (540, 1110)

    def test_valid_synthetic_success(self):
        from conveyor_geometry import calculate_firing_geometry_report
        report = calculate_firing_geometry_report(
            self.valid_center, "bottom", self.image_size,
            board_bounds=self.board_bounds, grid_size=self.grid_size,
            position_verified=True,
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["direction"], "up")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_on_bad_segment(self):
        from conveyor_geometry import calculate_firing_geometry_report
        report = calculate_firing_geometry_report(
            self.valid_center, 123, self.image_size
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a string", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valueerror_on_unknown_segment(self):
        from conveyor_geometry import calculate_firing_geometry_report
        report = calculate_firing_geometry_report(
            self.valid_center, "diagonal", self.image_size
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Unknown conveyor segment", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_on_non_numeric_center(self):
        from conveyor_geometry import calculate_firing_geometry_report
        report = calculate_firing_geometry_report(
            ("x", 500), "bottom", self.image_size
        )
        self.assertFalse(report["ok"])
        self.assertIn("must be a number", report["error"])

    def test_valueerror_on_invalid_image_size(self):
        from conveyor_geometry import calculate_firing_geometry_report
        report = calculate_firing_geometry_report(
            self.valid_center, "bottom", (0, 2220)
        )
        self.assertFalse(report["ok"])
        self.assertIn("Invalid screenshot dimensions", report["error"])

    def test_empty_or_edge_success_still_flags(self):
        from conveyor_geometry import calculate_firing_geometry_report
        report = calculate_firing_geometry_report(
            (0, 0), "top", self.image_size, position_verified=False
        )
        self.assertTrue(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        from conveyor_geometry import calculate_firing_geometry_report
        center = [540, 1110]
        before = center[:]
        calculate_firing_geometry_report(center, "right", self.image_size)
        self.assertEqual(center, before)

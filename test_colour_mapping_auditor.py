import json
import tempfile
import unittest
from pathlib import Path
from colour_mapping_auditor import audit

LEVEL39_FILES = (
    Path("data/vision_level39.json"),
    Path("data/shooter_detection.json"),
    Path("data/color_matches.json"),
)

class ColourMappingAuditorTests(unittest.TestCase):
    def setUp(self):
        self.board = {
            "grid_size": [2, 2],
            "board": [
                ["white", "cyan"],
                ["purple", "orange"]
            ],
            "raw_rgb": [
                [[255,255,255], [113,212,254]],
                [[232,47,245], [208,128,67]]
            ]
        }
        self.shooters = {
            "visible_shooters": [
                {"id":"top_1","color":{"name":"white","rgb":[240,240,240]}},
                {"id":"top_2","color":{"name":"cyan","rgb":[104,195,233]}},
                {"id":"top_3","color":{"name":"magenta","rgb":[225,43,237]}},
                {"id":"top_4","color":{"name":"brown","rgb":[193,121,63]}}
            ]
        }
        self.mappings = {
            "mappings": {
                "top_1":{"board_colour":"white","status":"visual_candidate"},
                "top_2":{"board_colour":"cyan","status":"visual_candidate"},
                "top_3":{"board_colour":"purple","status":"visual_candidate"},
                "top_4":{"board_colour":"orange","status":"visual_candidate"}
            }
        }

    def test_all_four_candidates_match(self):
        result = audit(self.board, self.shooters, self.mappings)
        self.assertEqual(
            [x["best_candidate"] for x in result["results"]],
            ["white", "cyan", "purple", "orange"]
        )

    def test_all_four_results_present(self):
        result = audit(self.board, self.shooters, self.mappings)
        self.assertEqual(len(result["results"]), 4)

    def test_existing_candidates_agree(self):
        result = audit(self.board, self.shooters, self.mappings)
        for item in result["results"]:
            self.assertEqual(
                item["existing_candidate"], item["best_candidate"]
            )

    def test_evidence_does_not_claim_gameplay_verification(self):
        result = audit(self.board, self.shooters, self.mappings)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["gameplay_taps_enabled"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertTrue(all(not x["verified"] for x in result["results"]))

    @unittest.skipUnless(
        all(path.is_file() for path in LEVEL39_FILES),
        "Private Level 39 evidence is not included in the public repository"
    )
    def test_actual_level39_data(self):
        board = json.loads(LEVEL39_FILES[0].read_text())
        shooters = json.loads(LEVEL39_FILES[1].read_text())
        mappings = json.loads(LEVEL39_FILES[2].read_text())
        result = audit(board, shooters, mappings)
        self.assertEqual(len(result["results"]), 4)
        self.assertEqual(
            [x["best_candidate"] for x in result["results"]],
            ["white", "cyan", "purple", "orange"]
        )

    def test_empty_shooters_keeps_safety_flags_false(self):
        empty_shooters = {"visible_shooters": []}
        result = audit(self.board, empty_shooters, self.mappings)
        self.assertEqual(result["results"], [])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["gameplay_taps_enabled"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertIn("warning", result)


    def test_missing_visible_shooters_raises(self):
        with self.assertRaises(ValueError):
            audit(self.board, {}, self.mappings)

    def test_missing_shooter_color_raises(self):
        bad_shooters = {"visible_shooters": [{"id": "top_1"}]}
        with self.assertRaises(TypeError):
            audit(self.board, bad_shooters, self.mappings)

    def test_empty_board_profiles_raises_on_rankings(self):
        empty_board = {
            "grid_size": [0, 0],
            "board": [],
            "raw_rgb": []
        }
        # Empty board is valid structurally; rankings empty yields None best
        result = audit(empty_board, self.shooters, self.mappings)
        self.assertEqual(result["results"][0]["best_candidate"], None)
        self.assertFalse(result["gameplay_verified"])

    def test_missing_mappings_key_raises(self):
        with self.assertRaises(TypeError):
            audit(self.board, self.shooters, {})


    def test_malformed_shooter_rgb_raises(self):
        bad = {
            "visible_shooters": [
                {"id": "top_1", "color": {"name": "white", "rgb": [240, 240]}}
            ]
        }
        with self.assertRaises(ValueError):
            audit(self.board, bad, self.mappings)

    def test_non_numeric_shooter_rgb_raises(self):
        bad = {
            "visible_shooters": [
                {"id": "top_1", "color": {"name": "white", "rgb": [240, 240, "x"]}}
            ]
        }
        with self.assertRaises(ValueError):
            audit(self.board, bad, self.mappings)

    def test_boolean_rgb_channel_raises(self):
        bad = {
            "visible_shooters": [
                {"id": "top_1", "color": {"name": "white", "rgb": [True, 240, 240]}}
            ]
        }
        with self.assertRaises(ValueError):
            audit(self.board, bad, self.mappings)

    def test_malformed_board_sample_raises(self):
        bad_board = {
            "grid_size": [1, 1],
            "board": [["white"]],
            "raw_rgb": [[[255, 255]]]
        }
        with self.assertRaises(ValueError):
            audit(bad_board, self.shooters, self.mappings)

    def test_non_finite_shooter_rgb_raises(self):
        for bad_channel in (float("inf"), float("-inf"), float("nan")):
            bad = {
                "visible_shooters": [
                    {"id": "top_1", "color": {"name": "white", "rgb": [bad_channel, 240, 240]}}
                ]
            }
            with self.assertRaises(ValueError):
                audit(self.board, bad, self.mappings)

    def test_non_finite_board_sample_raises(self):
        for bad_channel in (float("inf"), float("-inf"), float("nan")):
            bad_board = {
                "grid_size": [1, 1],
                "board": [["white"]],
                "raw_rgb": [[[bad_channel, 255, 255]]]
            }
            with self.assertRaises(ValueError):
                audit(bad_board, self.shooters, self.mappings)



    def test_non_dict_board_data_raises_type_error(self):
        with self.assertRaises(TypeError) as cm:
            audit(None, self.shooters, self.mappings)
        self.assertIn("board_data must be a dict", str(cm.exception))
        with self.assertRaises(TypeError):
            audit([], self.shooters, self.mappings)
        with self.assertRaises(TypeError):
            audit("not a dict", self.shooters, self.mappings)

    def test_non_dict_shooter_data_raises_type_error(self):
        with self.assertRaises(TypeError) as cm:
            audit(self.board, None, self.mappings)
        self.assertIn("shooter_data must be a dict", str(cm.exception))
        with self.assertRaises(TypeError):
            audit(self.board, [], self.mappings)

    def test_non_dict_mapping_data_raises_type_error(self):
        with self.assertRaises(TypeError) as cm:
            audit(self.board, self.shooters, None)
        self.assertIn("mapping_data must be a dict", str(cm.exception))
        with self.assertRaises(TypeError):
            audit(self.board, self.shooters, "bad")



class ColourMappingAuditorLabelValidationTests(unittest.TestCase):
    def setUp(self):
        self.shooters = {
            "visible_shooters": [
                {"id": "top_1", "color": {"name": "white", "rgb": [240, 240, 240]}}
            ]
        }
        self.mappings = {"mappings": {}}

    def _board_with(self, label):
        return {
            "grid_size": [1, 1],
            "board": [[label]],
            "raw_rgb": [[[255, 255, 255]]]
        }

    def test_invalid_non_string_colour_rejected(self):
        with self.assertRaises(ValueError) as cm:
            audit(self._board_with(123), self.shooters, self.mappings)
        self.assertIn("Invalid colour label", str(cm.exception))

    def test_boolean_colour_rejected(self):
        with self.assertRaises(ValueError) as cm:
            audit(self._board_with(True), self.shooters, self.mappings)
        self.assertIn("Invalid colour label", str(cm.exception))

    def test_empty_string_colour_rejected(self):
        with self.assertRaises(ValueError) as cm:
            audit(self._board_with(""), self.shooters, self.mappings)
        self.assertIn("Invalid colour label", str(cm.exception))

    def test_whitespace_only_colour_rejected(self):
        with self.assertRaises(ValueError) as cm:
            audit(self._board_with("   "), self.shooters, self.mappings)
        self.assertIn("Invalid colour label", str(cm.exception))

    def test_none_empty_cell_accepted(self):
        board = {
            "grid_size": [1, 2],
            "board": [[None, "white"]],
            "raw_rgb": [[[0, 0, 0], [255, 255, 255]]]
        }
        result = audit(board, self.shooters, self.mappings)
        self.assertIsInstance(result, dict)
        self.assertIn("white", result["board_colour_profiles"])
        self.assertNotIn(None, result["board_colour_profiles"])

    def test_internal_whitespace_label_accepted(self):
        result = audit(self._board_with("red blue"), self.shooters, self.mappings)
        self.assertIsInstance(result, dict)
        self.assertIn("red blue", result["board_colour_profiles"])

    def test_distance_valid_rgb(self):
        from colour_mapping_auditor import distance
        self.assertAlmostEqual(distance([0, 0, 0], [0, 0, 0]), 0.0)
        self.assertAlmostEqual(distance([0, 0, 0], [3, 4, 0]), 5.0)

    def test_distance_non_sequence_raises_type_error(self):
        from colour_mapping_auditor import distance
        with self.assertRaises(TypeError):
            distance("abc", [1, 2, 3])
        with self.assertRaises(TypeError):
            distance([1, 2, 3], 42)
        with self.assertRaises(TypeError):
            distance(None, [1, 2, 3])

    def test_distance_wrong_length_raises_value_error(self):
        from colour_mapping_auditor import distance
        with self.assertRaises(ValueError):
            distance([1, 2], [1, 2, 3])
        with self.assertRaises(ValueError):
            distance([1, 2, 3, 4], [1, 2, 3])

    def test_distance_non_numeric_raises_type_error(self):
        from colour_mapping_auditor import distance
        with self.assertRaises(TypeError):
            distance([1, 2, "3"], [1, 2, 3])
        with self.assertRaises(TypeError):
            distance([1, True, 3], [1, 2, 3])
        with self.assertRaises(TypeError):
            distance([1, 2, None], [1, 2, 3])

    def test_distance_non_finite_raises_value_error(self):
        from colour_mapping_auditor import distance
        for bad in (float("inf"), float("-inf"), float("nan")):
            with self.assertRaises(ValueError):
                distance([bad, 0, 0], [0, 0, 0])
            with self.assertRaises(ValueError):
                distance([0, 0, 0], [0, bad, 0])


if __name__ == "__main__":
    unittest.main(verbosity=2)


class ColourMappingAuditorAuditFilesFailClosedTests(unittest.TestCase):
    """Synthetic fail-closed regressions for colour_mapping_auditor.audit_files.

    Uses only tempfile inputs. No private fixtures or gameplay taps.
    """

    def _synthetic_files(self, tmp: Path):
        board = {
            "grid_size": [1, 1],
            "board": [["red"]],
            "raw_rgb": [[[200, 0, 0]]],
        }
        shooters = {
            "visible_shooters": [
                {"id": "s1", "color": {"name": "red", "rgb": [190, 10, 10]}}
            ]
        }
        mappings = {
            "mappings": {
                "s1": {"board_colour": "red", "status": "visual_candidate"}
            }
        }
        board_p = tmp / "board.json"
        shooter_p = tmp / "shooters.json"
        mapping_p = tmp / "mappings.json"
        board_p.write_text(json.dumps(board))
        shooter_p.write_text(json.dumps(shooters))
        mapping_p.write_text(json.dumps(mappings))
        return board_p, shooter_p, mapping_p

    def test_non_path_inputs_raise_before_filesystem(self):
        from colour_mapping_auditor import audit_files
        for bad in (None, 1, 3.14, [], {}, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    audit_files(bad, "s", "m", "o")
                self.assertIn("board_path", str(cm.exception))
                with self.assertRaises(TypeError) as cm:
                    audit_files("b", bad, "m", "o")
                self.assertIn("shooter_path", str(cm.exception))
                with self.assertRaises(TypeError) as cm:
                    audit_files("b", "s", bad, "o")
                self.assertIn("mapping_path", str(cm.exception))
                with self.assertRaises(TypeError) as cm:
                    audit_files("b", "s", "m", bad)
                self.assertIn("output_path", str(cm.exception))

    def test_non_object_json_raises(self):
        from colour_mapping_auditor import audit_files
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            board_p, shooter_p, mapping_p = self._synthetic_files(tmp)
            # Corrupt board to non-object
            board_p.write_text(json.dumps(["not", "object"]))
            with self.assertRaises(ValueError) as cm:
                audit_files(board_p, shooter_p, mapping_p, tmp / "out.json")
            self.assertIn("board JSON must be an object", str(cm.exception))

            # Restore and corrupt shooter
            board_p.write_text(json.dumps({
                "grid_size": [1, 1],
                "board": [["red"]],
                "raw_rgb": [[[200, 0, 0]]],
            }))
            shooter_p.write_text(json.dumps(["not", "object"]))
            with self.assertRaises(ValueError) as cm:
                audit_files(board_p, shooter_p, mapping_p, tmp / "out.json")
            self.assertIn("shooter JSON must be an object", str(cm.exception))

            # Corrupt mapping
            shooter_p.write_text(json.dumps({
                "visible_shooters": [
                    {"id": "s1", "color": {"name": "red", "rgb": [190, 10, 10]}}
                ]
            }))
            mapping_p.write_text(json.dumps(["not", "object"]))
            with self.assertRaises(ValueError) as cm:
                audit_files(board_p, shooter_p, mapping_p, tmp / "out.json")
            self.assertIn("mapping JSON must be an object", str(cm.exception))

    def test_valid_synthetic_write_preserves_safety_flags(self):
        from colour_mapping_auditor import audit_files
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            board_p, shooter_p, mapping_p = self._synthetic_files(tmp)
            out = tmp / "report.json"
            report = audit_files(board_p, shooter_p, mapping_p, out)
            self.assertTrue(out.exists())
            written = json.loads(out.read_text())
            self.assertFalse(written["gameplay_verified"])
            self.assertFalse(written["gameplay_taps_enabled"])
            self.assertFalse(written["live_execution_allowed"])
            self.assertFalse(written["game_taps_enabled"])
            self.assertEqual(report["gameplay_verified"], False)
            self.assertGreaterEqual(len(written.get("results", [])), 0)

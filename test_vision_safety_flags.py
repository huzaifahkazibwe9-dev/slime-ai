import unittest
from pathlib import Path

import vision


class VisionSafetyFlagsTests(unittest.TestCase):
    def test_safety_flags_are_hardcoded_false_in_source(self):
        # Lightweight offline check that the advisory output construction
        # includes the explicit safety flags. No private fixtures required.
        source = Path(vision.__file__).read_text()
        self.assertIn('"game_taps_enabled": False', source)
        self.assertIn('"live_execution_allowed": False', source)
        self.assertIn('"gameplay_verified": False', source)
        self.assertIn("print(\"Game taps enabled: False\")", source)
        self.assertIn("print(\"Live execution allowed: False\")", source)
        self.assertIn("print(\"Gameplay verified: False\")", source)


if __name__ == "__main__":
    unittest.main()

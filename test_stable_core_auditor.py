import tempfile
import unittest
from pathlib import Path

from stable_core_auditor import sha256


class StableCoreAuditorTests(unittest.TestCase):
    def test_sha256_rejects_non_path(self):
        with self.assertRaises(TypeError):
            sha256(None)
        with self.assertRaises(TypeError):
            sha256(123)
        with self.assertRaises(TypeError):
            sha256(["not", "a", "path"])

    def test_sha256_computes_known_hash(self):
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(b"hello stable core")
            tmp_path = tmp.name
        try:
            digest = sha256(tmp_path)
            # Pre-computed SHA-256 of the bytes above.
            self.assertEqual(
                digest,
                "1e7c74a3e361225659f76a1f4cc4fe80c7021eb4cc8a4bc74f7edca9ec955088",
            )
            # Path object also accepted.
            self.assertEqual(sha256(Path(tmp_path)), digest)
        finally:
            Path(tmp_path).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()

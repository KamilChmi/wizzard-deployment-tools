"""Single-writer staging demo. Inputs are synthetic bytes, not real software."""
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest


def stage(root, artifacts):
    """Build a candidate without mutating the accepted baseline or activating it."""
    root = Path(root)
    target = root / "candidate"
    if target.exists() or target.is_symlink():
        raise FileExistsError("candidate already exists")
    if set(artifacts) != {"example.exe.txt", "example.symbols.txt", "example.map.txt"}:
        raise ValueError("unexpected artifact inventory")
    with tempfile.TemporaryDirectory(dir=root, prefix=".staging-") as work:
        candidate = Path(work) / "ready"
        candidate.mkdir()
        for name, (payload, expected_digest) in sorted(artifacts.items()):
            staged = candidate / name
            staged.write_bytes(payload)
            if sha256(staged.read_bytes()).hexdigest() != expected_digest:
                raise ValueError("staged bytes did not match the manifest")
        (candidate / "status.txt").write_text("STAGED_NOT_ACTIVATED\n", encoding="utf-8")
        candidate.rename(target)
    return target


class StageTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.baseline = self.root / "accepted.txt"
        self.baseline.write_bytes(b"accepted baseline")
        self.items = {
            f"example.{key}.txt": (key.encode(), sha256(key.encode()).hexdigest())
            for key in ("exe", "symbols", "map")
        }

    def test_candidate_cannot_be_activated_or_overwritten(self):
        candidate = stage(self.root, self.items)
        self.assertEqual((candidate / "status.txt").read_text().strip(),
                         "STAGED_NOT_ACTIVATED")
        with self.assertRaises(FileExistsError):
            stage(self.root, self.items)
        self.assertEqual(self.baseline.read_bytes(), b"accepted baseline")

    def test_mismatch_discards_partial_staging(self):
        self.items["example.map.txt"] = (b"tampered", self.items["example.map.txt"][1])
        with self.assertRaises(ValueError):
            stage(self.root, self.items)
        self.assertEqual(list(self.root.iterdir()), [self.baseline])

    def test_missing_artifact_fails_before_staging(self):
        self.items.pop("example.exe.txt")
        with self.assertRaises(ValueError):
            stage(self.root, self.items)
        self.assertEqual(list(self.root.iterdir()), [self.baseline])


if __name__ == "__main__":
    unittest.main()

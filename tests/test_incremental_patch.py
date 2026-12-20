from dataclasses import replace
import unittest

from python.incremental_patch import PatchError, apply, manifest, plan


class IncrementalPatchTests(unittest.TestCase):
    def setUp(self):
        self.base = {"keep.txt": b"same", "tune.txt": b"before", "remove.txt": b"gone"}
        self.target = {"keep.txt": b"same", "tune.txt": b"after", "add.txt": b"new"}
        self.patch = plan(self.base, self.target)

    def test_only_new_and_changed_payloads_are_included(self):
        self.assertEqual(self.patch.writes, (("add.txt", b"new"), ("tune.txt", b"after")))
        self.assertEqual(self.patch.removals, ("remove.txt",))

    def test_result_is_detached_and_matches_target(self):
        candidate = apply(self.base, self.patch)
        self.assertEqual(candidate, self.target)
        candidate["tune.txt"] = b"changed outside transaction"
        self.assertEqual(self.base["tune.txt"], b"before")

    def test_unchanged_input_produces_empty_patch(self):
        unchanged = plan(self.base, self.base)
        self.assertFalse(unchanged.writes or unchanged.removals)
        self.assertIsNot(apply(self.base, unchanged), self.base)

    def test_wrong_baseline_is_rejected(self):
        with self.assertRaisesRegex(PatchError, "^BASELINE_MISMATCH$"):
            apply({"keep.txt": b"same"}, self.patch)

    def test_modified_payload_rejects_candidate_without_mutating_base(self):
        before = manifest(self.base)
        tampered = replace(self.patch, writes=(("add.txt", b"wrong"), ("tune.txt", b"after")))
        with self.assertRaisesRegex(PatchError, "^TARGET_MISMATCH$"):
            apply(self.base, tampered)
        self.assertEqual(manifest(self.base), before)

    def test_duplicate_writes_are_rejected(self):
        tampered = replace(self.patch, writes=self.patch.writes + (self.patch.writes[0],))
        with self.assertRaisesRegex(PatchError, "^INVALID_WRITES$"):
            apply(self.base, tampered)

    def test_wrong_removals_are_rejected(self):
        with self.assertRaisesRegex(PatchError, "^INVALID_REMOVALS$"):
            apply(self.base, replace(self.patch, removals=("keep.txt",)))

    def test_nested_or_ambiguous_names_are_rejected(self):
        for name in ("../outside.txt", "real/file.txt", "C:temp", "FILE.txt", "file."):
            with self.subTest(name=name), self.assertRaisesRegex(PatchError, "^INVALID_ASSET_NAME$"):
                manifest({name: b"content"})

    def test_target_identity_does_not_depend_on_input_order(self):
        self.assertEqual(manifest(self.target), manifest(dict(reversed(list(self.target.items())))))


if __name__ == "__main__":
    unittest.main()

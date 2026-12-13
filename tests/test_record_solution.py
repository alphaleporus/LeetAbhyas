import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RecordSolutionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.checkout = Path(temp.name)
        self.script = self.checkout / "record_solution.py"
        shutil.copyfile(ROOT / self.script.name, self.script)
        self.log = self.checkout / "submissions_log.json"
        self.old = json.loads((ROOT / self.log.name).read_text())
        self.assertTrue(self.old)
        self.log.write_text(json.dumps(self.old))
        self.archive = self.checkout / "auto_sync_bot" / "submissions"

    def run_cli(self, *args, source=None):
        return subprocess.run(
            [sys.executable, str(self.script), *args], input=source, capture_output=True,
            cwd=self.checkout,
        )

    def log_entries(self):
        return json.loads(self.log.read_text())

    def test_new_solve_then_duplicate(self):
        src = self.checkout / "Solution.java"
        src.write_text("class Solution {}\n")
        params = ("https://leetcode.com/problems/example-slug/description/", str(src), "--date", "2026-01-02")
        for _ in range(2):
            result = self.run_cli(*params)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.archive / "example-slug" / "example-slug.java").read_bytes(), src.read_bytes())
        new = self.log_entries()
        self.assertEqual(len(new), len(self.old) + 1)
        self.assertEqual([entry for entry in new if not str(entry["id"]).startswith("local:")], self.old)
        self.assertEqual(next(e["ts"] for e in new if e["slug"] == "example-slug"), 1767312000)

    def test_backfill_preserves_existing_id_and_legacy_export(self):
        existing = self.old[0]
        slug = existing["slug"]
        folder = self.archive / f"1-{slug}"
        folder.mkdir(parents=True)
        legacy = folder / "{slug}.{ext}"
        legacy.write_text("original")
        result = self.run_cli(slug, "-", "--language", "java", "--submission-id", str(existing["id"]), source=b"class Solution {}")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log_entries(), self.old)
        self.assertEqual(legacy.read_text(), "original")
        self.assertTrue((folder / f"{slug}.java").is_file())

    def test_blocks_unintended_overwrite_and_invalid_slug(self):
        args = ("some-problem", "-", "--language", "py")
        self.assertEqual(self.run_cli(*args, source=b"print(1)").returncode, 0)
        self.assertNotEqual(self.run_cli(*args, source=b"print(2)").returncode, 0)
        self.assertNotEqual(self.run_cli("../private", "-", "--language", "py", source=b"pass").returncode, 0)
        self.assertEqual((self.archive / "some-problem" / "some-problem.py").read_bytes(), b"print(1)")
        self.assertEqual(len(self.log_entries()), len(self.old) + 1)
        self.assertEqual(self.run_cli(*args, "--replace", source=b"print(2)").returncode, 0)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Tests for the llms-full.txt sync check in ci/check_docs.py."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402

GOOD = "# All\n\n- `a.md`\n- `b.md`\n\n# === a.md ===\n\n# A\n\ntext\n\n# === b.md ===\n\n# B\n"


class LlmsFullTest(unittest.TestCase):
    def check(self, combined):
        with tempfile.TemporaryDirectory() as tmp:
            files = {"a.md": "# A\n\ntext\n", "b.md": "# B\n", "llms-full.txt": combined}
            for name, text in files.items():
                if text is not None:
                    with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                        fh.write(text)
            saved = check_docs.REPO_ROOT
            check_docs.REPO_ROOT = tmp
            try:
                return check_docs.check_llms_full()
            finally:
                check_docs.REPO_ROOT = saved

    def test_in_sync_passes(self):
        self.assertEqual(self.check(GOOD), [])

    def test_changed_section_fails(self):
        errors = self.check(GOOD.replace("text", "old text"))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("section 'a.md' differs from its source", errors[0])

    def test_source_list_mismatch_fails(self):
        errors = self.check(GOOD.replace("- `b.md`\n", ""))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("does not match the embedded sections", errors[0])

    def test_missing_source_fails(self):
        errors = self.check(GOOD.replace("b.md", "gone.md"))
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("source 'gone.md' does not exist", errors[0])

    def test_no_sections_fails(self):
        self.assertIn("no '# === path ===' sections", self.check("# All\n")[0])

    def test_missing_file_fails(self):
        self.assertIn("file is missing", self.check(None)[0])


if __name__ == "__main__":
    unittest.main()

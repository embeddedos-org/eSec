#!/usr/bin/env python3
"""Tests for ci/check_docs.py (stdlib unittest; run: python3 -m unittest discover -s ci)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402


class FencedCodeTest(unittest.TestCase):
    def check(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "page.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            return check_docs.check_h1(path, "page.md") + check_docs.check_links(path, "page.md")

    def test_comment_in_shell_block_is_not_an_h1(self):
        doc = "# Page\n\n```bash\n# clone the repo\ngit clone x\n```\n"
        self.assertEqual(self.check(doc), [])

    def test_tilde_fence_and_longer_backtick_fence(self):
        doc = "# Page\n\n~~~sh\n# one\n~~~\n\n````md\n```\n# two\n```\n````\n"
        self.assertEqual(self.check(doc), [])

    def test_link_syntax_inside_code_block_is_not_checked(self):
        doc = "# Page\n\n```markdown\nSee [the guide](docs/your-page.md).\n```\n"
        self.assertEqual(self.check(doc), [])

    def test_prose_is_still_checked(self):
        doc = "# Page\n\n```\ncode\n```\n\n# Second\n\n[x](missing.md)\n"
        errors = self.check(doc)
        self.assertEqual(len(errors), 2, errors)
        self.assertIn("expected exactly one H1, found 2 (line 1, line 7)", errors[0])
        self.assertIn("page.md:9: dangling relative link 'missing.md'", errors[1])

    def test_indented_h1_is_detected(self):
        doc = "   # Page\n"
        self.assertEqual(self.check(doc), [])

    def test_indented_duplicate_h1_is_caught(self):
        doc = "# Page\n\n  # Second\n"
        errors = self.check(doc)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("expected exactly one H1, found 2", errors[0])

    def test_four_space_indent_is_not_h1(self):
        doc = "# Page\n\n    # code indent\n"
        self.assertEqual(self.check(doc), [])

    def test_unclosed_fence_hides_the_rest(self):
        doc = "# Page\n\n```\n# not a heading\n"
        self.assertEqual(self.check(doc), [])


class SecurityTxtExpiresTest(unittest.TestCase):
    def check(self, expires):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "security.txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("Contact: mailto:security@example.org\nExpires: %s\n" % expires)
            saved = check_docs.SECURITY_TXT
            check_docs.SECURITY_TXT = path
            try:
                return check_docs.check_security_txt()
            finally:
                check_docs.SECURITY_TXT = saved

    def test_rfc3339_date_times_pass(self):
        for value in (
            "2099-10-04T00:00:00.000Z",
            "2099-10-04T00:00:00Z",
            "2099-10-04t00:00:00z",
            "2099-10-04 00:00:00Z",
            "2099-10-04T05:30:00+05:30",
            "2099-10-04T00:00:00.5-08:00",
        ):
            self.assertEqual(self.check(value), [], value)

    def test_iso8601_forms_outside_rfc3339_fail(self):
        for value in (
            "2099-10-04",  # date only
            "20991004",  # basic format
            "2099-W40-1",  # week date
            "2099-10-04T00",  # no minutes or seconds
            "2099-10-04T00:00:00",  # no UTC offset
        ):
            errors = self.check(value)
            self.assertEqual(len(errors), 1, value)
            self.assertIn("is not an RFC 3339 date-time", errors[0])

    def test_past_date_still_fails(self):
        errors = self.check("2000-01-01T00:00:00Z")
        self.assertEqual(len(errors), 1)
        self.assertIn("is in the past", errors[0])


class RootRelativeLinkTest(unittest.TestCase):
    """Root-relative links (/docs/foo.md) must resolve inside the repo, not /."""

    def test_root_relative_link_resolves_within_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Set up a minimal repo structure
            docs = os.path.join(tmp, "docs")
            os.makedirs(docs)
            target = os.path.join(docs, "guide.md")
            with open(target, "w", encoding="utf-8") as fh:
                fh.write("# Guide\n")
            # A doc that links with a root-relative path
            page = os.path.join(docs, "index.md")
            with open(page, "w", encoding="utf-8") as fh:
                fh.write("# Index\n\nSee [guide](/docs/guide.md).\n")

            saved = check_docs.REPO_ROOT
            check_docs.REPO_ROOT = tmp
            try:
                errors = check_docs.check_links(page, "docs/index.md")
            finally:
                check_docs.REPO_ROOT = saved
            self.assertEqual(errors, [], errors)

    def test_root_relative_link_to_missing_file_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            docs = os.path.join(tmp, "docs")
            os.makedirs(docs)
            page = os.path.join(docs, "index.md")
            with open(page, "w", encoding="utf-8") as fh:
                fh.write("# Index\n\nSee [missing](/docs/nope.md).\n")

            saved = check_docs.REPO_ROOT
            check_docs.REPO_ROOT = tmp
            try:
                errors = check_docs.check_links(page, "docs/index.md")
            finally:
                check_docs.REPO_ROOT = saved
            self.assertEqual(len(errors), 1)
            self.assertIn("dangling relative link", errors[0])


class LinkSyntaxTest(unittest.TestCase):
    """Link forms the check used to skip, or to report by mistake."""

    def check(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            repo = os.path.join(tmp, "repo")
            os.makedirs(os.path.join(repo, "sub"))
            for name in ("repo/ok.md", "repo/a b.md", "outside.md"):
                with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                    fh.write("# Page\n")
            page = os.path.join(repo, "page.md")
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(text + "\n")
            saved = check_docs.REPO_ROOT
            check_docs.REPO_ROOT = repo
            try:
                return check_docs.check_links(page, "page.md")
            finally:
                check_docs.REPO_ROOT = saved

    def test_valid_forms_pass(self):
        for text in (
            '[x](ok.md "title")',
            "[x](<ok.md>)",
            "[x](a%20b.md)",
            "[x](<a b.md>)",
            "[dir](sub/)",
            "[x][r]\n\n[r]: ok.md",
            "[r]: https://example.org/missing.md",
            "Note.[^1]\n\n[^1]: missing.md is only mentioned here",
            "`[x](missing.md)`",
            "``a ` [x](missing.md)``",
        ):
            self.assertEqual(self.check(text), [], text)

    def test_dangling_forms_fail(self):
        for text in (
            '[x](missing.md "title")',
            "[x](missing.md 'title')",
            "[x](<missing.md>)",
            "[x](missing%20page.md)",
            "[dir](missing/)",
            "[x][r]\n\n[r]: missing.md",
            "[![ok](ok.md)](missing.md)",
            "`code` [x](missing.md) `code`",
        ):
            errors = self.check(text)
            self.assertEqual(len(errors), 1, (text, errors))
            self.assertIn("dangling relative link", errors[0])

    def test_link_outside_the_repository_fails(self):
        errors = self.check("[x](../outside.md)")
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("points outside the repository", errors[0])


class DocFilesTest(unittest.TestCase):
    def test_policy_agent_notes_and_decisions_are_checked(self):
        found = {os.path.relpath(p, check_docs.REPO_ROOT) for p in check_docs.doc_files()}
        for name in ("README.md", "SECURITY.md", "AGENTS.md",
                     os.path.join("decisions", "RATIFY-ADR-207.md"),
                     os.path.join("docs", "cvd-intake.md")):
            self.assertIn(name, found)


if __name__ == "__main__":
    unittest.main()

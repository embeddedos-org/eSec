#!/usr/bin/env python3
"""Tests for the #fragment check in ci/check_docs.py."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_docs  # noqa: E402

OTHER = """# Other page

## 1. The three CRA deadlines
## What happens next?
## Same
## Same
## `code` and [a link](x.md)
## Snake_case \u2014 dash ##
<a id="Explicit"></a>

```sh
# not a heading
```
"""


class AnchorTest(unittest.TestCase):
    def check(self, link):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in (("other.md", OTHER), ("page.md", "# Page\n\n## Here\n\n%s\n" % link)):
                with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                    fh.write(text)
            saved = check_docs.REPO_ROOT
            check_docs.REPO_ROOT = tmp
            try:
                return check_docs.check_anchors(os.path.join(tmp, "page.md"), "page.md")
            finally:
                check_docs.REPO_ROOT = saved

    def test_valid_fragments_pass(self):
        for target in (
            "#here",
            "other.md#1-the-three-cra-deadlines",
            "/other.md#what-happens-next",
            "other#same",
            "other.md#same-1",
            "other.md#code-and-a-link",
            "other.md#snake_case--dash",
            "other.md#Explicit",
            "other.md#",
            "https://example.org/other.md#nope",
            "missing.md#nope",  # reported by check_links()
        ):
            self.assertEqual(self.check("[x](%s)" % target), [], target)

    def test_missing_fragments_fail(self):
        for target in ("#nope", "other.md#nope", "/other.md#nope", "other#same-2",
                       "other.md#not-a-heading"):
            errors = self.check("[x](%s)" % target)
            self.assertEqual(len(errors), 1, (target, errors))
            self.assertIn("heading that does not exist", errors[0])

    def test_code_span_is_ignored(self):
        self.assertEqual(self.check("`[x](#nope)`"), [])


if __name__ == "__main__":
    unittest.main()

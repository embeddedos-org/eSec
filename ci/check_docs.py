#!/usr/bin/env python3
"""Minimal docs check for the eSec repo (docs-only).

Checks (stdlib only):
  1. Every doc (docs/**/*.md, decisions/**/*.md, README.md, SECURITY.md and
     AGENTS.md) has exactly one H1. The GitHub-wiki navigation file
     docs/wiki/_Sidebar.md is exempt (it is a link list, not a document).
     Lines inside fenced code blocks (``` or ~~~) are code, not Markdown:
     a "# comment" there is not an H1, and link syntax there is not a link.
  2. Every relative link in every doc resolves to an existing file or
     directory in the repo. That covers inline links and images, with or
     without a title, and reference definitions (`[label]: target`). Link
     syntax inside an inline code span is code, not a link. GitHub-wiki-style extensionless links (e.g. `[Home](Home)`)
     resolve to `<page>.md` next to the linking file. Absolute URLs
     (http/https/mailto/...) are skipped. A #fragment on a link to a
     Markdown file, or on its own, must match a heading (as GitHub slugs
     it) or an explicit HTML id/name in the target; check_anchors() does it.
  3. .well-known/security.txt carries the RFC 9116 mandatory fields
     (Contact, Expires), its Expires value is an RFC 3339 date-time with
     a UTC offset (RFC 9116 section 2.5.5), and that date is not in the past. An
     expired security.txt silently breaks the CRA reporting path
     documented in docs/cra-reporting.md, so expiry is a hard failure
     here, not a warning that can age unnoticed.
  4. Every document embedded in llms-full.txt is identical to its source
     file, and the "Sources, in order" list names the same documents.
     llms-full.txt is maintained by hand, so it can drift silently.

Exits non-zero with clear messages when anything fails.
"""

import os
import re
import sys
from datetime import datetime, timezone
from urllib.parse import unquote

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC_DIRS = ("docs", "decisions")
ROOT_DOCS = ("README.md", "SECURITY.md", "AGENTS.md")
H1_EXEMPT = {os.path.join("docs", "wiki", "_Sidebar.md")}

# The destination of an inline link or image: `](target)`, `](<target>)`, and
# either form followed by a quoted title. Matching from `](` also finds the
# outer link of a linked image, `[![alt](image)](target)`.
LINK_RE = re.compile(
    r"""\]\(\s*(<[^<>]*>|[^)\s]+)(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?\s*\)"""
)
# A link reference definition, `[label]: target`; `[^label]:` is a footnote.
REF_DEF_RE = re.compile(r"^ {0,3}\[(?!\^)[^\]]+\]:\s*(<[^<>]*>|\S+)")
# An inline code span: a backtick run, closed by a run of the same length.
CODE_SPAN_RE = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)")
SECURITY_TXT = os.path.join(REPO_ROOT, ".well-known", "security.txt")
ABS_URL_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
LLMS_SECTION_RE = re.compile(r"^# === (\S+) ===$", re.MULTILINE)
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
# RFC 3339 section 5.6 date-time: full-date "T" full-time, where full-time
# ends in a time-offset ("Z" or +hh:mm / -hh:mm). The section 5.6 note
# allows lower-case t/z and a space in place of the "T".
RFC3339_DATE_TIME_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}[Tt ]\d{2}:\d{2}:\d{2}(\.\d+)?([Zz]|[+-]\d{2}:\d{2})$"
)


def doc_files():
    """All markdown docs: DOC_DIRS, recursively, plus ROOT_DOCS."""
    found = []
    for doc_dir in DOC_DIRS:
        for dirpath, dirnames, filenames in os.walk(os.path.join(REPO_ROOT, doc_dir)):
            dirnames.sort()
            for name in sorted(filenames):
                if name.endswith(".md"):
                    found.append(os.path.join(dirpath, name))
    for name in ROOT_DOCS:
        path = os.path.join(REPO_ROOT, name)
        if os.path.isfile(path):
            found.append(path)
    return found


def prose_lines(path):
    """(line number, text) for each line outside fenced code blocks.

    A fence opens with 3+ backticks or tildes (up to 3 spaces of indent) and
    closes with a line of the same character, at least as long, and nothing
    else. An unclosed fence runs to the end of the file (CommonMark).
    """
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    fence = None
    for n, line in enumerate(lines, 1):
        match = FENCE_RE.match(line)
        if fence is None:
            if match:
                fence = match.group(1)
            else:
                yield n, line
        elif (match and match.group(1)[0] == fence[0]
              and len(match.group(1)) >= len(fence)
              and not line.strip().lstrip(fence[0])):
            fence = None


def check_h1(path, rel):
    errors = []
    h1s = [n for n, line in prose_lines(path)
           if re.match(r"^ {0,3}# ", line)]
    if rel in H1_EXEMPT:
        return errors
    if len(h1s) != 1:
        errors.append(
            "%s: expected exactly one H1, found %d (%s)"
            % (rel, len(h1s), ", ".join("line %d" % n for n in h1s) or "none")
        )
    return errors


def link_targets(line):
    """Link destinations on one line of prose, without any <...> around them."""
    line = CODE_SPAN_RE.sub("", line)
    targets = [m.group(1) for m in LINK_RE.finditer(line)]
    definition = REF_DEF_RE.match(line)
    if definition:
        targets.append(definition.group(1))
    return [t[1:-1] if t.startswith("<") else t for t in targets]


def in_repo(path):
    return os.path.commonpath([REPO_ROOT, path]) == REPO_ROOT


def check_links(path, rel):
    errors = []
    base = os.path.dirname(path)
    for n, line in prose_lines(path):
        for raw in link_targets(line):
            target = raw.strip()
            if not target or ABS_URL_RE.match(target) or target.startswith("#"):
                continue
            target = unquote(target.split("#", 1)[0])  # strip anchor fragment
            if not target:
                continue
            if target.startswith("/"):
                candidate = os.path.normpath(
                    os.path.join(REPO_ROOT, target.lstrip("/"))
                )
            else:
                candidate = os.path.normpath(os.path.join(base, target))
            resolved = candidate if os.path.exists(candidate) else None
            if resolved is None and not os.path.splitext(candidate)[1]:
                # GitHub-wiki convention: extensionless page links mean <page>.md
                with_md = candidate + ".md"
                if os.path.isfile(with_md):
                    resolved = with_md
            if resolved is None:
                errors.append(
                    "%s:%d: dangling relative link '%s' (no such file)"
                    % (rel, n, raw)
                )
            elif not in_repo(resolved):
                errors.append(
                    "%s:%d: relative link '%s' points outside the repository"
                    % (rel, n, raw)
                )
    return errors


def heading_slug(text):
    """GitHub's anchor for a heading, before any duplicate suffix."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)  # keep link text only
    text = re.sub(r"<[^>]+>", "", text).strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def anchors(path):
    """Every fragment that resolves in a Markdown file."""
    found, counts = set(), {}
    for _, line in prose_lines(path):
        found.update(re.findall(r"""<[^>]*\s(?:id|name)=["']([^"']+)["']""", line))
        heading = re.match(r"^ {0,3}#{1,6}[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$", line)
        if heading:
            slug = heading_slug(heading.group(1))
            seen = counts.get(slug, 0)
            counts[slug] = seen + 1
            found.add("%s-%d" % (slug, seen) if seen else slug)
    return found


def check_anchors(path, rel):
    """Fragments on links to Markdown files. Missing files are check_links()'s."""
    errors = []
    for n, line in prose_lines(path):
        for match in LINK_RE.finditer(re.sub(r"`[^`]*`", "", line)):
            target = match.group(1).strip("<>")
            if ABS_URL_RE.match(target) or "#" not in target:
                continue
            page, fragment = (unquote(p) for p in target.split("#", 1))
            base = REPO_ROOT if page.startswith("/") else os.path.dirname(path)
            dest = os.path.normpath(os.path.join(base, page.lstrip("/"))) if page else path
            if not os.path.splitext(dest)[1]:
                dest += ".md"  # GitHub-wiki page link
            if not fragment or not dest.endswith(".md") or not os.path.isfile(dest):
                continue
            if fragment.lower() not in {a.lower() for a in anchors(dest)}:
                errors.append(
                    "%s:%d: link '%s' points to a heading that does not exist"
                    % (rel, n, target)
                )
    return errors


def check_security_txt():
    """RFC 9116: Contact and Expires are mandatory; Expires must be future."""
    errors = []
    rel = ".well-known/security.txt"
    if not os.path.isfile(SECURITY_TXT):
        return ["%s: file is missing" % rel]
    fields = {}
    with open(SECURITY_TXT, encoding="utf-8") as fh:
        for line in fh.read().splitlines():
            if ":" in line and not line.lstrip().startswith("#"):
                key, _, value = line.partition(":")
                fields.setdefault(key.strip().lower(), value.strip())
    for required in ("contact", "expires"):
        if not fields.get(required):
            errors.append("%s: RFC 9116 mandatory field '%s' is missing" % (rel, required))
    raw_expires = fields.get("expires")
    if raw_expires:
        # datetime.fromisoformat() also takes ISO 8601 forms that RFC 3339
        # does not (a bare date, a week date, no UTC offset), so match the
        # RFC 3339 shape first and parse only what passes.
        try:
            if not RFC3339_DATE_TIME_RE.match(raw_expires):
                raise ValueError(raw_expires)
            expires = datetime.fromisoformat(
                raw_expires.replace("Z", "+00:00").replace("z", "+00:00")
            )
        except ValueError:
            errors.append(
                "%s: Expires '%s' is not an RFC 3339 date-time with a UTC "
                "offset (e.g. 2027-10-04T00:00:00Z)" % (rel, raw_expires)
            )
            return errors
        if expires <= datetime.now(timezone.utc):
            errors.append(
                "%s: Expires %s is in the past — an expired security.txt "
                "breaks the CRA reporting path (docs/cra-reporting.md); "
                "renew it before it lapses" % (rel, raw_expires)
            )
    return errors


def check_llms_full():
    """Each `# === path ===` section of llms-full.txt must equal its source."""
    rel = "llms-full.txt"
    path = os.path.join(REPO_ROOT, rel)
    if not os.path.isfile(path):
        return ["%s: file is missing" % rel]
    with open(path, encoding="utf-8") as fh:
        parts = LLMS_SECTION_RE.split(fh.read())
    listed = re.findall(r"^- `([^`]+)`$", parts[0], re.MULTILINE)
    embedded = parts[1::2]
    errors = []
    if not embedded:
        errors.append("%s: no '# === path ===' sections found" % rel)
    if listed != embedded:
        errors.append(
            "%s: the source list %s does not match the embedded sections %s"
            % (rel, listed, embedded)
        )
    for name, body in zip(embedded, parts[2::2]):
        source = os.path.join(REPO_ROOT, name)
        if not os.path.isfile(source):
            errors.append("%s: source '%s' does not exist" % (rel, name))
            continue
        with open(source, encoding="utf-8") as fh:
            if fh.read().strip("\n") != body.strip("\n"):
                errors.append(
                    "%s: section '%s' differs from its source; copy the "
                    "source file into it" % (rel, name)
                )
    return errors


def main():
    files = doc_files()
    if not files:
        print("FAIL: no markdown docs found", file=sys.stderr)
        return 1
    errors = []
    errors.extend(check_security_txt())
    errors.extend(check_llms_full())
    for path in files:
        rel = os.path.relpath(path, REPO_ROOT)
        errors.extend(check_h1(path, rel))
        errors.extend(check_links(path, rel))
        errors.extend(check_anchors(path, rel))
    if errors:
        print("FAIL: docs check found %d problem(s):" % len(errors))
        for err in errors:
            print("  - %s" % err)
        return 1
    print("OK: %d docs checked, one H1 each, all relative links resolve" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())

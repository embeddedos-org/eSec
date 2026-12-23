# Execution flow

## Scope

What runs in this repository. There is no runtime code.

## What runs

1. `.github/workflows/ci.yml`, job `docs`, runs on pushes and pull requests to
   `master`. It runs `python3 ci/check_docs.py`.
2. `ci/check_docs.py` checks that each `docs/**/*.md` and `decisions/**/*.md`, and the
   root `README.md`, `SECURITY.md` and `AGENTS.md`, has one H1, that relative links resolve, and that `.well-known/security.txt` has
   `Contact` and `Expires` and has not expired.
3. `python3 -m unittest discover -s ci` runs the unit tests of the check.

The check does not run the security code. That code is built and tested in
`eos` (see the eos README for its CTest targets).

```mermaid
sequenceDiagram
  participant PR as Pull request
  participant CI as ci.yml docs job
  participant Check as ci/check_docs.py
  PR->>CI: push or pull_request to master
  CI->>Check: python3 ci/check_docs.py
  Check-->>CI: exit 0 (OK) or exit 1 (FAIL)
```

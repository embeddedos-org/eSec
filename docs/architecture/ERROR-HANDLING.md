# eSec: error handling

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Error model and codes

The only executable component is the docs check ([ci/check_docs.py](../../ci/check_docs.py)):

| Exit code | Meaning | Output |
| --- | --- | --- |
| 0 | Every check passed | `OK: <n> docs checked, one H1 each, all relative links resolve` |
| 1 | One or more problems | `FAIL: docs check found <n> problem(s):` followed by one line per problem |
| 1 | No Markdown docs found | `FAIL: no markdown docs found under docs/` on stderr |

Problem classes reported by `main()`: a document without exactly one H1 (`check_h1`), a relative link that resolves to no file (`check_links`), and for `.well-known/security.txt` a missing file, a missing `Contact` or `Expires` field, an `Expires` value that is not an RFC 3339 date-time with a UTC offset, or an `Expires` date in the past (`check_security_txt`). The module docstring states that expiry is a hard failure, not a warning.

## Timeouts and retries

- The script has no network calls, no timeouts and no retries.
- [.github/workflows/ci.yml](../../.github/workflows/ci.yml) sets no `timeout-minutes`; the GitHub default applies.
- [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) uses a per-pull-request `concurrency` group with `cancel-in-progress: true`, so a superseded run is cancelled rather than publishing an older verdict.

## What counts as pass, fail and not run

```mermaid
flowchart TD
  START["CI job docs"] --> RUN{"check_docs.py ran?"}
  RUN -->|"no: cancelled, timed out, not started"| NR["Not run: never a pass (ADR-208)"]
  RUN -->|"yes"| EXIT{"exit code"}
  EXIT -->|"0"| PASS["Pass"]
  EXIT -->|"1"| FAIL["Fail"]
```

Following ADR-208, a timeout, a cancelled run or a stub is never counted as a pass. The unit tests in [ci/test_check_docs.py](../../ci/test_check_docs.py) are not run by CI, so their result is "not run" for any CI-based claim.

## Recovery and rollback

There is no deployed state to roll back. A failing docs check is recovered by fixing the document or renewing `security.txt` and pushing again. Disclosure-process recovery (missed targets) is handled on the advisory itself ([SECURITY.md](../../SECURITY.md), "What happens next").

## Logging

The docs check writes to stdout (and stderr for the no-docs case); the CI job log is the only record. No structured log or evidence record is produced.

## Current state

Error handling exists only for the docs check, as described above. No runtime status or error codes exist in this repository.

## Target state (v10.2.1)

- eSec runtime units produce stable, namespaced status and error codes with unknown-code handling, retryability and side-effect semantics (EC17).
- Application statuses distinguish received, authorized, accepted, executing, completed, rejected, expired and outcome_unknown; a transport or tool exit is not a result (`architecture.md` §5.2, "Results and time").
- A restart never authorizes command replay; on reboot the epoch is re-established and earlier handles and leases expire (`architecture.md` §5.2; EC18).
- An approval path gated on `eos-trustd` does not proceed without a decision; an unavailable or timed-out decision is not an approval (ADR-208, EI19).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No EC17 status and error namespace is defined for eSec units, and the contract has no home yet | Contract index: EC17 `current_schema_ref` "none", authority "contract index (home is open decision 4)"; no error-code file in this repository | EI09 ([eSec#21](https://github.com/embeddedos-org/eSec/issues/21)), OD-4 |

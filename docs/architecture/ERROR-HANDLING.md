# eSec: error handling

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Error model and codes

### Docs check

The only executable component is [ci/check_docs.py](../../ci/check_docs.py). Every check function returns a list of error strings; `main()` collects them and decides the exit code.

| Exit code | Meaning | Output |
| --- | --- | --- |
| 0 | Every check passed | stdout: `OK: <n> docs checked, one H1 each, all relative links resolve` |
| 1 | One or more problems | stdout: `FAIL: docs check found <n> problem(s):` then one indented `- <message>` line per problem |
| 1 | No Markdown docs found | stderr: `FAIL: no markdown docs found under docs/` |
| 1 | Uncaught exception (for example a document that is not valid UTF-8) | Python traceback; the interpreter's default exit status |

Problem messages, by producing function:

| Function | Message format | Condition |
| --- | --- | --- |
| `check_h1` | `<rel>: expected exactly one H1, found <n> (line <a>, line <b>)` or `(none)` | Not exactly one line matching `^ {0,3}#` plus a space outside fences; `docs/wiki/_Sidebar.md` exempt |
| `check_links` | `<rel>:<line>: dangling relative link '<target>' (no such file)` | A relative or root-relative target that is not a file and has no `<target>.md` sibling |
| `check_security_txt` | `.well-known/security.txt: file is missing` | No file |
| `check_security_txt` | `.well-known/security.txt: RFC 9116 mandatory field '<contact or expires>' is missing` | Field absent or empty |
| `check_security_txt` | `.well-known/security.txt: Expires '<value>' is not an RFC 3339 date-time with a UTC offset (e.g. 2027-10-04T00:00:00Z)` | Value fails `RFC3339_DATE_TIME_RE` or `datetime.fromisoformat`; the function returns at once, so no expiry message follows |
| `check_security_txt` | `.well-known/security.txt: Expires <value> is in the past — an expired security.txt breaks the CRA reporting path (docs/cra-reporting.md); renew it before it lapses` | `expires <= datetime.now(timezone.utc)`; a value equal to the current instant counts as expired |

The module docstring states the policy behind the last row: an expired `security.txt` is a hard failure, "not a warning that can age unnoticed".

### Unit tests

`python3 -m unittest discover -s ci` exits 0 when all 13 cases pass and non-zero on any failure or error, printing `Ran <n> tests` and `OK` or `FAILED (...)`. CI does not run it, so no CI exit code exists for it.

### Disclosure and CRA processes

| Situation | Defined handling | Source |
| --- | --- | --- |
| Advisories unavailable to the reporter | Public issue "Security contact request" with no technical details; a maintainer opens a private channel | [SECURITY.md](../../SECURITY.md), "Reporting a vulnerability" |
| Response target missed (for example hardware validation needed) | Maintainers say so on the advisory "rather than go quiet" | [SECURITY.md](../../SECURITY.md), "What happens next" |
| Field unknown at filing time | File anyway; "unknown, under assessment" is acceptable at 24 hours | [docs/cra-reporting.md](../cra-reporting.md), "The channel, and who files"; [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §3 |
| Severity uncertain | Treat as severe; over-reporting within the deadlines is safe | [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §1 |
| Exploitation uncertain | File the early notification and update it; do not wait for certainty | [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §2 |
| Reporter blank section | Not accepted; "unknown" is | [docs/cvd-intake.md](../cvd-intake.md) |

## Timeouts and retries

- The docs check makes no network calls and has no timeouts or retries.
- [.github/workflows/ci.yml](../../.github/workflows/ci.yml) sets no `timeout-minutes`; the GitHub default applies.
- [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) uses a per-pull-request `concurrency` group with `cancel-in-progress: true`, so a superseded run is cancelled rather than publishing an older verdict (header comment).
- Process deadlines: acknowledgement 2 business days, triage 7 days, fix 30 or 90 days ([SECURITY.md](../../SECURITY.md)); CRA 24 hours, 72 hours, 14 days ([docs/cra-reporting.md](../cra-reporting.md); see the clock inconsistency in [EXECUTION-FLOW.md](EXECUTION-FLOW.md#gaps)).

## What counts as pass, fail and not run

```mermaid
flowchart TD
  START["CI job docs"] --> RUN{"check_docs.py ran to completion?"}
  RUN -->|"no: cancelled, timed out, not started"| NR["Not run: never a pass (ADR-208)"]
  RUN -->|"yes"| EXIT{"exit code"}
  EXIT -->|"0"| PASS["Pass"]
  EXIT -->|"1: FAIL list"| FAIL["Fail"]
  EXIT -->|"1: traceback"| FAIL
  UT["ci/test_check_docs.py"] -->|"not invoked by any workflow"| NR2["Not run, for any CI-based claim"]
  LI["linked-issue job cancelled by a newer run"] --> NR3["Not run; the newer run's verdict counts"]
```

Following ADR-208, a timeout, a cancelled run or a stub is never counted as a pass. A local `Ran 13 tests ... OK` is local evidence only (recorded in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#docs-check-and-its-tests)); it is not CI evidence.

## Recovery and rollback

There is no deployed state to roll back. A failing docs check is recovered by fixing the document or renewing `security.txt` and pushing again; the expiry message names the remedy ("renew it before it lapses"), and [docs/cra-reporting.md](../cra-reporting.md) asks for the date to be reviewed whenever the file is touched and at least yearly. Disclosure-process recovery (missed targets) is handled on the advisory itself. After every incident the runbook asks for a "lessons" section in the advisory and a runbook review ([docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §5).

## Logging

The docs check writes to stdout (and stderr for the no-docs case); the CI job log is the only record. No structured log or evidence record is produced. Process records (timestamps, classification, case references) live in the private advisory ([docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §4).

## Current state

Error handling exists for the docs check (exact messages above) and, as written procedure, for the disclosure and CRA processes. No runtime status or error codes exist in this repository.

## Target state (v10.2.1)

- eSec runtime units produce stable, namespaced status and error codes with unknown-code handling, retryability and side-effect semantics (EC17).
- Application statuses distinguish received, authorized, accepted, executing, completed, rejected, expired and outcome_unknown; a transport or tool exit is not a result (`architecture.md` §5.2, "Results and time").
- A restart never authorizes command replay; on reboot the epoch is re-established and earlier handles and leases expire (`architecture.md` §5.2; EC18).
- An approval path gated on `eos-trustd` does not proceed without a decision; an unavailable or timed-out decision is not an approval (ADR-208, EI19). The flow-matrix negative acceptance for flow F06 ("wrong role, expired approval") and flow F07 ("deny changed args or revoked capability") defines the first error cases.
- CI jobs emit typed results, with skip, timeout and unavailable reported as not run (EC06; EI28).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No EC17 status and error namespace is defined for eSec units, and the contract has no home yet | Contract index: EC17 `current_schema_ref` "none", authority "contract index (home is open decision 4)" | EI09 ([eSec#21](https://github.com/embeddedos-org/eSec/issues/21)), OD-4 |
| The docs check emits text, not a typed result | [ci/check_docs.py](../../ci/check_docs.py) `main()`; [.github/workflows/ci.yml](../../.github/workflows/ci.yml) | EI28 ([.github#61](https://github.com/embeddedos-org/.github/issues/61)) |

# eSec: execution flow

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Entry points

| Entry point | Kind | Path |
| --- | --- | --- |
| `python3 ci/check_docs.py` | CLI script, `main()` | [ci/check_docs.py](../../ci/check_docs.py) |
| `python3 -m unittest discover -s ci` | Unit tests of the docs check | [ci/test_check_docs.py](../../ci/test_check_docs.py) |
| CI workflow "CI", job `docs` | Push and pull request to `master` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| "Linked issue policy" workflow, job `policy` | Pull request opened, edited, reopened, synchronised | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Private security advisory | Human process | [SECURITY.md](../../SECURITY.md) |

There is no boot, service start or library entry point.

## Main sequence diagrams

Docs check in CI:

```mermaid
sequenceDiagram
  participant Dev as Contributor
  participant GH as GitHub Actions
  participant Chk as ci/check_docs.py
  Dev->>GH: push or pull request to master
  GH->>GH: checkout, setup Python 3.13
  GH->>Chk: python3 ci/check_docs.py
  Chk->>Chk: check_security_txt()
  Chk->>Chk: check_h1() and check_links() per doc
  Chk-->>GH: exit 0 (OK) or 1 (FAIL with list)
```

Disclosure (human process, [SECURITY.md](../../SECURITY.md)):

```mermaid
sequenceDiagram
  participant R as Reporter
  participant A as Private advisory
  participant M as Maintainers
  R->>A: report using docs/cvd-intake.md
  M->>A: acknowledge (target 2 business days)
  M->>A: triage (target 7 days)
  M->>A: fix and coordinated disclosure
```

## Build, test and release flow through the allowlisted workflows

- Build: none.
- Test: [.github/workflows/ci.yml](../../.github/workflows/ci.yml) runs `python3 ci/check_docs.py`. The unit tests in [ci/test_check_docs.py](../../ci/test_check_docs.py) are documented in [README.md](../../README.md) ("Quick start") but are not run by that workflow.
- Release: no `release.yml`; the GitHub API reported 0 tags and 0 releases for embeddedos-org/eSec on 2026-12-15.
- Allowlist: the organisation allows only `ci.yml`, `pr-policy.yml`, `codeql.yml`, `scorecard.yml`, `scheduled.yml`, `release.yml` and `docs.yml` (end-to-end flow, "CI lanes"). `ci.yml` is on the list; `linked-issue.yml` is not. Consolidation is tracked in [eSec#19](https://github.com/embeddedos-org/eSec/issues/19).

## Place in the end-to-end flow

| Stage | eSec role (target unless stated) | Backlog |
| --- | --- | --- |
| 7 Release | Signing policy owner; release signer acts under eSec release policy | EI10 |
| 8 Factory and provisioning | Identity enrolment policy; `trustd` enrols device identity (Z1) | EI10, EI19 |
| 9 Deploy | `trustd` and `auditd` base units | EI19, EI09 |
| 10 Operate | Policy, identity and audit; decides whether a request is allowed together with eFlow | EI09, EI14, EI19 |
| 11 Update and recovery | Trust epoch and keys | EI10, EI19 |
| All stages (today) | CVD policy for every repository | none |

## Current state

Only the docs check and the linked-issue policy run ([.github/workflows/ci.yml](../../.github/workflows/ci.yml), [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml)). Running both commands at this commit, with this directory present, gave `OK: 20 docs checked, one H1 each, all relative links resolve` and `Ran 13 tests ... OK` (local runs on 2026-12-15; CI runs only the first).

## Target state (v10.2.1)

- All jobs inside allowlisted workflow files, under the organisation workflow guard and approval gate (end-to-end flow, "CI lanes"; EI18).
- When code lands: build and unit tests in `ci.yml`; negative tests for Z1 decisions (an agent or MCP call cannot cause a device command without an eSec decision and a controller check) in eFlow and eos `ci.yml` (ADR-207 verification table).
- Signing only in `release.yml` on tag push, never in a pull-request run (ADR-205 decision 8).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| `linked-issue.yml` is not an allowlisted workflow file name | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml); end-to-end flow "CI lanes" allowlist | [eSec#19](https://github.com/embeddedos-org/eSec/issues/19) |
| No eSec policy document exists for the stages that name eSec as target owner (signing policy, identity enrolment, trust epoch and keys) | End-to-end flow stages 7, 8 and 11; no such document under `docs/` | EI10 ([eSec#22](https://github.com/embeddedos-org/eSec/issues/22)) |
| CI does not run the docs-check unit tests | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) has one step, `python3 ci/check_docs.py`; [README.md](../../README.md) "Quick start" documents `python3 -m unittest discover -s ci` | [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| The wiki mirror is stale: it says no root SECURITY file and no tests exist, but both exist | [docs/wiki/Security.md](../wiki/Security.md), [docs/wiki/Home.md](../wiki/Home.md), [docs/wiki/Development.md](../wiki/Development.md) (snapshot of commit `7eecc2a`); [SECURITY.md](../../SECURITY.md); [ci/test_check_docs.py](../../ci/test_check_docs.py) | [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |

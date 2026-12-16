# eSec: execution flow

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Entry points

| Entry point | Kind | Path | Trigger |
| --- | --- | --- | --- |
| `python3 ci/check_docs.py` | CLI script, `sys.exit(main())` | [ci/check_docs.py](../../ci/check_docs.py) | CI job `docs`; local |
| `python3 -m unittest discover -s ci` | Unit tests of the docs check (13 cases) | [ci/test_check_docs.py](../../ci/test_check_docs.py) | Local only |
| Workflow "CI", job `docs` ("Docs check") | GitHub Actions | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) | `push` and `pull_request` to `master` |
| Workflow "Linked issue policy", job `policy` | Reusable-workflow call | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) | `pull_request`: `opened`, `edited`, `reopened`, `synchronize` |
| Private security advisory | Human process | [SECURITY.md](../../SECURITY.md), [docs/cvd-intake.md](../cvd-intake.md) | Reporter |
| CRA reporting | Human process | [docs/cra-reporting.md](../cra-reporting.md), [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) | Triage confirms an actively exploited vulnerability or a severe incident |

There is no boot, service start or library entry point.

## Main sequence diagrams

### Docs check in CI

```mermaid
sequenceDiagram
  participant Dev as Contributor
  participant GH as GitHub Actions
  participant Chk as ci/check_docs.py
  Dev->>GH: push or pull request to master
  GH->>GH: actions/checkout v4, actions/setup-python v5 (3.13)
  GH->>Chk: python3 ci/check_docs.py
  Chk->>Chk: doc_files() (docs/**.md and README.md)
  Chk->>Chk: check_security_txt()
  loop each document
    Chk->>Chk: check_h1(), check_links() over prose_lines()
  end
  Chk-->>GH: exit 0 "OK: n docs checked ..." or exit 1 "FAIL: ..."
```

### Linked-issue policy

```mermaid
sequenceDiagram
  participant Dev as Contributor
  participant GH as GitHub Actions
  participant Pol as .github linked-issue-policy.yml at 9c70a24
  Dev->>GH: open, edit, reopen or synchronise a pull request
  GH->>GH: cancel an in-progress run for the same pull request
  GH->>Pol: call with policy_ref 9c70a24
  Pol->>Pol: query closing issue references
  Pol-->>GH: verdict as a check run
```

### Coordinated disclosure

```mermaid
sequenceDiagram
  participant R as Reporter
  participant A as Private advisory on eSec
  participant M as Maintainers
  participant E as ENISA platform
  R->>A: report using docs/cvd-intake.md
  M->>A: acknowledge (target 2 business days)
  M->>A: record arrival and confirmation timestamps, classify (runbook §2)
  alt actively exploited or severe incident
    M->>E: early warning within 24 h
    M->>E: notification within 72 h
    M->>E: final report (runbook: 14 days)
  end
  M->>A: triage (target 7 days), fix (30 or 90 days)
  M->>A: coordinated disclosure, CVE if applicable
```

The timing targets come from [SECURITY.md](../../SECURITY.md) "What happens next"; the CRA steps from [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §4. No record in the repository shows that this sequence has been run; it is not verified.

## Build, test and release flow through the allowlisted workflows

- Build: none.
- Test: [.github/workflows/ci.yml](../../.github/workflows/ci.yml) runs `python3 ci/check_docs.py`. The unit tests in [ci/test_check_docs.py](../../ci/test_check_docs.py) are documented in [README.md](../../README.md) ("Quick start") but are not run by that workflow.
- Release: no `release.yml`; the GitHub API reported 0 tags and 0 releases for embeddedos-org/eSec on 2026-12-15 and 2026-12-16.
- Allowlist: the organisation allows only `ci.yml`, `pr-policy.yml`, `codeql.yml`, `scorecard.yml`, `scheduled.yml`, `release.yml` and `docs.yml` (end-to-end flow, "CI lanes"). `ci.yml` is on the list; `linked-issue.yml` is not. Consolidation is tracked in [eSec#19](https://github.com/embeddedos-org/eSec/issues/19).

```mermaid
flowchart LR
  PUSH["push to master"] --> CIJ["ci.yml job docs"]
  PR["pull request to master"] --> CIJ
  PR --> LIJ["linked-issue.yml job policy"]
  CIJ --> CHK["python3 ci/check_docs.py"]
  LIJ --> POL[".github linked-issue-policy.yml"]
  LOCAL["local developer"] --> UT["python3 -m unittest discover -s ci"]
  UT -.->|"not in CI"| CIJ
```

## Place in the end-to-end flow

| Stage | eSec role (target unless stated) | Backlog |
| --- | --- | --- |
| 7 Release | Owner of the release-signing policy is undecided between `.github` release rules and eSec | OD-11, EI10 |
| 8 Factory and provisioning | Identity enrolment policy; `trustd` enrols device identity (Z1, flow F27) | EI10, EI19 |
| 9 Deploy | `trustd` and `auditd` base units | EI19, EI09 |
| 10 Operate | Policy, identity and audit; decides with eFlow whether a request is allowed (flow F06, flow F07, flow F17) | EI09, EI14, EI19 |
| 11 Update and recovery | Trust epoch and keys (flow F19); maintenance approval (flow F18) | EI10 |
| 12 Feedback and change (today) | Org-wide intake of private security reports and CRA reporting; eSec is not among the stage's owning repositories | README gap 4 |
| All stages (today) | CVD policy for every repository | none |

### Diagram 05: build DAG

eSec has no node in `diagrams/05-build-dag.mmd` because it builds nothing. Its policy would govern node APPROVE ("Independent review and signature") if OD-11 assigns the signing policy to eSec. When Z1 code lands, `eos-trustd` and `eos-auditd` enter as native builds under ENV and FW and must pass VERIFY before REL.

### Diagram 07: update and feedback loop

| Node in `diagrams/07-update-feedback.mmd` | eSec part | Status |
| --- | --- | --- |
| INC "Operate: observed incident or new requirement" | Security incidents enter through the eSec advisory channel | Policy exists ([SECURITY.md](../../SECURITY.md)) |
| ISSUE "Triage + issue + org ADR + change-impact analysis" | Security triage happens in a private advisory, not a public issue ([SECURITY.md](../../SECURITY.md); EI15); CRA classification and clock ([docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md)) | Partial; the diagram has no private path (README gap 4) |
| APPROVE "Approving review + release signature" | Signing policy if OD-11 assigns it | Not implemented |
| COMP "Compatibility, authority and maintenance mode valid?" | Trust epoch and maintenance approval (flow F18, flow F19) | Not implemented (EI10) |

```mermaid
flowchart TD
  INC["Operate: incident (diagram 07 INC)"] --> SECQ{"Security-relevant?"}
  SECQ -->|"no"| ISSUE["Public issue, triage, ADR (diagram 07 ISSUE)"]
  SECQ -->|"yes"| ADV["Private advisory on eSec (SECURITY.md)"]
  ADV --> CRA{"Actively exploited or severe? (runbook §2)"}
  CRA -->|"yes"| ENISA["24 h, 72 h, 14 d reports"]
  CRA -->|"no"| FIX["Private fix, coordinated disclosure"]
  ENISA --> FIX
  FIX --> PLAN["New plan and lock (diagram 07 PLAN)"]
  ISSUE --> PLAN
```

This diagram shows the current eSec process placed on diagram 07; the SECQ branch is not in the organisation diagram.

### Diagram 08: qualification lanes

| Node in `diagrams/08-qualification-lanes.mmd` | eSec part | Status |
| --- | --- | --- |
| E0 "G0: inventory, contracts, ownership, security track EI15, claims EI16" | Hosts the org-wide advisory channel; ADR-207 ratification record; CODEOWNERS (OD-7); claims in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) | Partial |
| E2 "G3-G4: identity, link, lifecycle" | G3 connectivity and trust and G4 lifecycle list eSec (`architecture.md` gate table); EI09, EI10, EI19 | Not implemented |
| G5, G6, E4, E5 | G9 register entries (C06, C08, I06, I10, K01 to K03) fall in E5 | Not implemented |

## Current state

Only the docs check and the linked-issue policy run ([.github/workflows/ci.yml](../../.github/workflows/ci.yml), [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml)). Running both local commands at a7e75ed on 2026-12-16 (Python 3.15.0), with this directory present, gave `OK: 20 docs checked, one H1 each, all relative links resolve` and `Ran 13 tests ... OK`; CI runs only the first.

## Target state (v10.2.1)

- All jobs inside allowlisted workflow files, under the organisation workflow guard and approval gate (end-to-end flow, "CI lanes"; EI18).
- Typed results for every CI job (pass, fail, blocked, not run, unsupported, cancelled) using EC06 fields once EI04 defines them (EI28).
- When code lands: build and unit tests in `ci.yml`; negative tests for Z1 decisions (an agent or MCP call cannot cause a device command without an eSec decision and a controller check) in eFlow and eos `ci.yml` (ADR-207 verification table).
- Signing only in `release.yml` on tag push, never in a pull-request run (ADR-205; EB:B13).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| `linked-issue.yml` is not an allowlisted workflow file name | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml); end-to-end flow "CI lanes" allowlist | [eSec#19](https://github.com/embeddedos-org/eSec/issues/19) |
| No eSec policy document exists for the stages that name eSec as target owner (identity enrolment, trust epoch and keys) | End-to-end flow stages 8 and 11; no such document under `docs/` | EI10 ([eSec#22](https://github.com/embeddedos-org/eSec/issues/22)) |
| CI does not run the docs-check unit tests | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) has one run step; [README.md](../../README.md) "Quick start" documents `python3 -m unittest discover -s ci` | [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| The wiki mirror is stale | [docs/wiki/Security.md](../wiki/Security.md), [docs/wiki/Development.md](../wiki/Development.md) (snapshot of `7eecc2a`) | [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| Stage 12 and diagram 07 do not place the private security-report path eSec runs | End-to-end flow stage 12 "Owning repos"; `diagrams/07-update-feedback.mmd` node ISSUE; register C09 owner | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) ([README.md](README.md#gaps) gap 4) |
| The CRA documents disagree: (a) [docs/cra-reporting.md](../cra-reporting.md) "The clock" sets the final report at "14 days after a fix is available", while [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §1 runs all clocks from triage confirmation; (b) the `security.txt` template in [docs/cra-reporting.md](../cra-reporting.md) says `Expires: <one year from issue, ISO 8601 UTC>`, while [ci/check_docs.py](../../ci/check_docs.py) accepts only an RFC 3339 date-time with offset; (c) runbook §5 says the intake "Triage notes" already hold the two timestamps and the CRA classification, but [docs/cvd-intake.md](../cvd-intake.md) has no such fields | The three paths cited | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) ([README.md](README.md#gaps) gap 6) |

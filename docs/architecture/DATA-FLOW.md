# eSec: data flow

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Data objects and formats

Current objects (all defined in this repository):

| Object | Format | Where defined | Store | Cross-repository contract |
| --- | --- | --- | --- | --- |
| Vulnerability report | Markdown sections copied into a GitHub private security advisory: Affected component, Description, Reproduction, Impact, Suggested fix, Reporter, Triage notes | [docs/cvd-intake.md](../cvd-intake.md) | GitHub private advisory (not the repository) | None; organisation policy in [SECURITY.md](../../SECURITY.md) |
| Security contact record | RFC 9116 text, `key: value` lines: `Contact`, `Expires` (RFC 3339 date-time with offset, checked), `Preferred-Languages`, `Policy` | [.well-known/security.txt](../../.well-known/security.txt) | Repository | None |
| CRA notification | Early warning (24 hours), notification (72 hours), final report (14 days); fields mapped from intake sections | [docs/cra-reporting.md](../cra-reporting.md) "The clock"; [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §1 and §3 | ENISA single reporting platform (outside the organisation) | None |
| CRA triage record | Report-arrival and triage-confirmation timestamps, classification and rationale | [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §2 and §4 | Advisory triage notes | None |
| Repository docs | Markdown, one H1 each (except `docs/wiki/_Sidebar.md`) | `docs/**`, [README.md](../../README.md) | Repository | None |
| Concatenated docs | Plain text with `# === <path> ===` separators | [llms-full.txt](../../llms-full.txt) | Repository | None |
| Docs-check result | One `OK:` line, or a `FAIL:` line followed by indented `- <file>:<line>: <message>` items; exit code 0 or 1 | [ci/check_docs.py](../../ci/check_docs.py), `main()` | CI job log | None (EC06 not produced) |
| Linked-issue verdict | Decided by the pinned `.github` reusable workflow from a live query of the pull request's closing issues | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) header comment | GitHub check run | None |

Target objects (design requirements, none implemented):

| Object | Format | Source | Contract |
| --- | --- | --- | --- |
| Authorization request and scoped decision | User or task identity, operation, target scope, exact arguments, expected state, expiry | flow F06, flow F07; diagram 06 edge POL to WF | **No row** in the contract index (README gap 1) |
| Audit record | Correlation IDs, bounded redacted record, append only | flow F17 | **No row** (README gap 1) |
| Enrolment record | Device identity, approved lifecycle state, audit | flow F27 | **No row** (README gap 1) |
| Maintenance approval | Exact manifest, maintenance role and mode, expiry | flow F18 | EC09 (reference via EI10) |
| Model bundle signature policy | Digest, format, rights; signature verified on load | contract index | EC11 (eSec co-authority) |
| Agent and context request | Agent manifest, task budget, approval bound to arguments | contract index | EC14 (eSec consumer) |
| Observation, request, result | Typed runtime envelope with epoch and expiry | contract index | EC10 |
| Status and error | Namespaced codes | contract index | EC17 |
| Time and counter | Epoch and monotonic counter | contract index | EC18 |

## Flow diagram

Current state:

```mermaid
flowchart LR
  R["Reporter"] -->|"cvd-intake.md sections"| ADV["Private security advisory (GitHub)"]
  R -.->|"fallback: contact request, no details"| ISS["Public issue"]
  ADV -->|"triage per SECURITY.md"| M["eSec maintainers"]
  M -->|"timestamps, classification"| ADV
  M -->|"24 h, 72 h, 14 d per runbook"| ENISA["ENISA single reporting platform"]
  KEV["KEV listing"] -->|"standing trigger"| M
  DOCS["docs/**, README.md"] --> CHK["ci/check_docs.py"]
  TXT[".well-known/security.txt"] --> CHK
  CHK -->|"OK or FAIL, exit code"| CI["CI job log"]
  DOCS -->|"by hand"| LLMS["llms-full.txt"]
```

Target (v10.2.1), from the gateway runtime view (`diagrams/06-runtime.mmd`) and the flow matrix:

```mermaid
flowchart LR
  API["eos-apid Z2"] -->|"flow F06"| POL["eos-trustd Z1 (target)"]
  WF["Durable workflow Z2 (OD-9)"] -->|"flow F07"| POL
  AGT["Agent or MCP Z3"] -->|"flow F13: proposal only"| WF
  POL -->|"scoped decision"| WF
  WF -->|"flow F08: current decision"| DEVD["eos-deviced Z2"]
  POL -->|"flow F17"| AUD["eos-auditd Z1 (target)"]
  WF -->|"flow F17"| AUD
  CTX["eDB context Z2"] -->|"flow F12: access check at retrieval"| AGT
  FAC["Factory role Z4"] -->|"flow F27"| POL
  POL -->|"flow F18"| UPD["eos-updated Z4"]
  ART["Z6 artifact service"] -->|"flow F19: trust epoch"| UPD
```

## Flow-matrix rows eSec takes part in

From `baseline/flow-matrix.csv`. eSec's runtime code does not exist, so every row is "not implemented"; the forbidden rows F28 to F34 are listed as required controls in [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#forbidden-flows-to-deny).

| Flow | Source to destination | Class | eSec role | Required authority or constraint | Negative acceptance | Status |
| --- | --- | --- | --- | --- | --- | --- |
| flow F06 | Z2 operator API to Z1 trustd | authorize | Decider | Verified user, operation and target scope | Wrong role, expired approval | not implemented (EI19) |
| flow F07 | Z2 workflowd to Z1 trustd | authorize | Decider | Task/agent identity and exact args/expected state | Deny changed args or revoked capability | not implemented (EI19, EI09, EI14) |
| flow F08 | Z2 operator API/workflowd to Z2 deviced | request | Supplies the current decision | Current decision and allowed operation | Reject unauthorized or expired request | not implemented |
| flow F12 | Z2 state/context to Z3 agent | data | Context-fabric access policy | Data scope, access check at retrieval, redaction | Cross-tenant, stale or revoked source denied | not implemented (EI09) |
| flow F17 | Z2/Z1 authorized producer to Z1 auditd | audit | Receiver | Correlation IDs, bounded redacted record | Deny deletion and unbounded log pressure | not implemented (EI19) |
| flow F18 | Z1 authorized operator to Z4 updated | maintenance approval | Source | Exact manifest, maintenance role/mode, expiry | Ordinary workflow/agent cannot activate | not implemented (EI10) |
| flow F19 | Z6 artifact service to Z4 updated | artifact | Trust epoch owner | Verified metadata/digest, size and trust epoch | Wrong signer, corrupt/expired package | not implemented (EI10) |
| flow F24 | Z5 CI to Z5 independent signer | candidate/evidence | Signing policy, if OD-11 assigns it | Source digest, tests, role separation | Unapproved candidate rejected; no key export | not implemented (OD-11) |
| flow F25 | Z5 independent signer to Z6 artifact service | release | Same | Signed manifest and actual artifact digest | Consumer verification failure | not implemented (OD-11) |
| flow F27 | Z4 factory role to Z1 enrollment | provision | Receiver | Device identity, approved lifecycle state, audit | Duplicate/unauthorized enrollment | not implemented (EI10, EI19) |

Flow F13 (Z3 agent/MCP adapter to Z2 workflowd) has no eSec party; the written controls in [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) are a policy input to its constraints ("task, tool schema, budgets and caller identity").

## Persistence

- Today: only the files in this repository. Advisory content, triage notes and CRA case references are held in GitHub private advisories and are not stored in the repository ([SECURITY.md](../../SECURITY.md); [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §4 step 7). The role-holders for CRA filing live "in the private advisory template, not in this public doc" ([docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §5).
- Target: an audit store that is separately protected and allows no audit deletion (`architecture.md` §5.3; end-to-end flow authority table, "Policy and audit"; flow F17 and flow F29). Register C12 names "eSec + eDB audit sink"; eDB provides a security audit log today according to `architecture.md` §1.2, but no decision links it to `eos-auditd`.

## Provenance and evidence records produced

- Today: the CI job log of the docs check ([.github/workflows/ci.yml](../../.github/workflows/ci.yml)). It is not a typed evidence record in the ADR-208 sense and no EC06 test receipt is produced (EI28). The unit tests leave no CI record at all.
- Today, process evidence: the runbook requires two timestamps and a classification rationale per confirmed report, kept in the private advisory ([docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §2 and §4). Whether any such record exists is not verifiable from the repository.
- Target: typed evidence per operation (ADR-208) for policy decisions and audit appends; signature verification records for release and model artifacts under ADR-205 and EC11.

## Current state

eSec moves no runtime data. The only data flows are disclosure reports and CRA notifications through GitHub private advisories and the ENISA platform ([SECURITY.md](../../SECURITY.md), [docs/cvd-intake.md](../cvd-intake.md), [docs/cra-reporting.md](../cra-reporting.md)), and repository files read by the docs check ([ci/check_docs.py](../../ci/check_docs.py)).

## Target state (v10.2.1)

- Approval decisions bound to actual arguments for agent tools and workflow requests (`architecture.md` §5.2, "Agent tools"; flow F07; EC14; EI09, EI14).
- Model admission rejects unauthenticated, replayed or invalid models (EI09 acceptance; EC11).
- MQTT expiry and correlation travel in the EC10 envelope (ADR-207 decision 6).
- Identity and authorization for eDB and eOffice are delegated to eSec (ADR-207 decision 8, EI09, EI21).
- Retrieval inherits permissions and rejects or labels stale or conflicting inputs (`architecture.md` context fabric; flow F12; register AO03).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The contract index has no row for the authorization request and decision (flow F06, flow F07), the audit record (flow F17) or the enrolment record (flow F27) | `contracts/contract-index.csv` EC01 to EC19; EI29 acceptance names only "application identity (eSec)" | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) ([README.md](README.md#gaps) gap 1) |
| No eSec-side definition of its EC14 consumer role or its EC11 co-authority role | Contract index: EC14 `current_schema_ref` "none", authority "eFlow/eVera/eDB/eSec"; EC11 authority "eAI/eLLM + eSec"; no corresponding file here | EI09 ([eSec#21](https://github.com/embeddedos-org/eSec/issues/21)) |
| Audit store owner for `eos-auditd` is not decided | `architecture.md` §1.2 (eDB holds a security audit log) and §5.1 (`eos-auditd` owned by eSec); register C12 | EI19 ([eos#629](https://github.com/embeddedos-org/eos/issues/629)) |
| The intake template has no fields for the timestamps and CRA classification that the runbook says it holds | [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §5; [docs/cvd-intake.md](../cvd-intake.md) "Triage notes" | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) ([README.md](README.md#gaps) gap 6) |

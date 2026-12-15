# eSec: data flow

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Data objects and formats

| Object | Format | Where defined | Cross-repository contract |
| --- | --- | --- | --- |
| Vulnerability report | Markdown template filled into a private security advisory | [docs/cvd-intake.md](../cvd-intake.md) | None (organisation policy, [SECURITY.md](../../SECURITY.md)) |
| Security contact | RFC 9116 text file | [.well-known/security.txt](../../.well-known/security.txt) | None |
| Repository docs | Markdown | `docs/`, [README.md](../../README.md) | None |
| Docs-check result | Text on stdout and process exit code | [ci/check_docs.py](../../ci/check_docs.py), `main()` | None |
| Model bundle (target) | Digest, format, rights; signature verified on load | contract index | EC11 (eSec co-authority) |
| Agent and context request (target) | Agent manifest, task budget, approval bound to arguments | contract index | EC14 (eSec consumer) |
| Observation, request, result (target) | Typed runtime envelope | contract index | EC10 (gateway units) |
| Status and error (target) | Namespaced codes | contract index | EC17 |

## Flow diagram

Current state:

```mermaid
flowchart LR
  R["Reporter"] -->|"intake template"| ADV["Private security advisory (GitHub)"]
  ADV -->|"triage per SECURITY.md"| M["eSec maintainers"]
  M -->|"CRA clock per runbook"| ENISA["ENISA single reporting platform"]
  DOCS["docs/, README.md, security.txt"] --> CHK["ci/check_docs.py"]
  CHK -->|"OK or FAIL, exit code"| CI["CI job log"]
```

Target (v10.2.1), from the gateway runtime view in `architecture.md` §5.1:

```mermaid
flowchart LR
  API["eos-apid (Z2)"] --> WF["Durable workflow (Z2, OD-9)"]
  AGT["Agent or MCP (Z3)"] -->|"proposal only"| WF
  WF -->|"EC14 request"| POL["eos-trustd (Z1, target)"]
  POL -->|"scoped decision"| WF
  POL --> AUD["eos-auditd (Z1, target)"]
  WF --> DEVD["eos-deviced (Z2)"]
```

## Persistence

- Today: only the files in this repository. Advisory content is held by GitHub's private advisory feature and is not stored in the repository ([SECURITY.md](../../SECURITY.md)).
- Target: an audit store that is separately protected and allows no audit deletion (`architecture.md` §5.3; end-to-end flow authority table, "Policy and audit"). Its storage backend is not chosen; eDB provides a security audit log today according to `architecture.md` §1.2, but no decision links it to `eos-auditd`.

## Provenance and evidence records produced

- Today: the CI job log of the docs check ([.github/workflows/ci.yml](../../.github/workflows/ci.yml)). It is not a typed evidence record in the ADR-208 sense and no EC06 test receipt is produced.
- Target: typed evidence per operation (ADR-208) for policy decisions and audit appends; signature verification records for release and model artifacts under ADR-205 and EC11.

## Current state

eSec moves no runtime data. The only data flows are disclosure reports through GitHub private advisories ([SECURITY.md](../../SECURITY.md), [docs/cvd-intake.md](../cvd-intake.md)) and repository files read by the docs check ([ci/check_docs.py](../../ci/check_docs.py)).

## Target state (v10.2.1)

- Approval decisions bound to actual arguments for agent tools and workflow requests (`architecture.md` §5.2, "Agent tools"; EC14; EI09, EI14).
- Model admission rejects unauthenticated, replayed or invalid models (EI09 acceptance; EC11).
- MQTT expiry and correlation travel in the EC10 envelope (ADR-207 decision 6).
- Identity and authorization for eDB and eOffice are delegated to eSec (ADR-207 decision 8, EI09, EI21).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No eSec-side definition of its EC14 consumer role (approval bound to arguments) or its EC11 co-authority role (model signature policy) | Contract index: EC14 `current_schema_ref` is "none", authority "eFlow/eVera/eDB/eSec"; EC11 authority "eAI/eLLM + eSec"; no corresponding file in this repository | EI09 ([eSec#21](https://github.com/embeddedos-org/eSec/issues/21)) |
| Audit store owner for `eos-auditd` is not decided | `architecture.md` §1.2 (eDB holds a security audit log) and gateway unit table (`eos-auditd` owned by eSec); no decision record links them | EI19 ([eos#629](https://github.com/embeddedos-org/eos/issues/629)) |

# eSec: security architecture

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

Open security findings are tracked through private security advisories (backlog item EI15); this document does not describe them.

## Assets

| Asset | Today or target | Where |
| --- | --- | --- |
| Organisation CVD policy and its integrity | Today | [SECURITY.md](../../SECURITY.md) |
| Security contact and its validity period | Today | [.well-known/security.txt](../../.well-known/security.txt) |
| Confidentiality of vulnerability reports | Today | Held in GitHub private security advisories, not in this repository ([SECURITY.md](../../SECURITY.md)) |
| Integrity of security documents and CI | Today | `docs/`, `ci/`, `.github/` |
| Device identities and enrolment records | Target (Z1) | end-to-end flow, authority table "Identity enrolment" |
| Policy decisions and the audit log | Target (Z1) | end-to-end flow, authority table "Policy and audit" |
| Release signing policy | Target | end-to-end flow, stage 7 |
| Trust epoch and keys | Target | end-to-end flow, stage 11 |

## Trust boundaries and zones (ADR-207)

Today the boundaries are organisational: the public repository and issue tracker on one side, the private advisory channel on the other; contributors propose changes through pull requests that the organisation linked-issue policy checks ([.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml)).

Target zones follow ADR-207 (seven zones Z0 to Z6). eSec owns Z1: trust, policy, key use and separately protected audit (`architecture.md` §5.3).

```mermaid
flowchart LR
  subgraph PUBLIC["Public"]
    REP["Reporter"]
    CONTRIB["Contributor pull requests"]
    ISS["Public issues"]
  end
  subgraph PRIVATE["Private channel"]
    ADV["Private security advisory"]
  end
  subgraph REPO["eSec repository"]
    POL["SECURITY.md, security.txt, docs"]
    CI["CI: docs check, linked-issue policy"]
  end
  REP -->|"report"| ADV
  REP -.->|"contact request only, no details"| ISS
  CONTRIB -->|"pull request"| CI
  CI -->|"checks"| POL
```

Target zone view (design requirement, not implemented):

```mermaid
flowchart TB
  Z5["Z5 engineering, CI, offline signing"] -->|"signed artifacts only"| Z4["Z4 maintenance and factory"]
  Z3["Z3 agents, models, apps"] -->|"proposal only"| Z2["Z2 local services and workflow"]
  Z2 -->|"request with arguments"| Z1["Z1 eSec: identity, policy, keys, audit"]
  Z1 -->|"scoped decision"| Z2
  Z2 -->|"validated request"| Z0["Z0 device controller and protection"]
  Z6["Z6 site, fleet, cloud"] -->|"desired state via events"| Z2
```

## Identities, keys and signing

- Today: the repository holds no keys, performs no signing and publishes no release (no `release.yml`; 0 tags and 0 releases reported by the GitHub API on 2026-12-15).
- Target (ADR-205): six separate authorities with separate credentials (drafting, evidence, protected generation, release signing, factory programming, field installation). Signing identities are not available to pull-request CI and signing runs only in `release.yml` on tag push (decision 8). No autonomous agent invokes signing or another irreversible operation (decision 9).
- Target (end-to-end flow, authority table): `trustd` enrols a unique device identity in an approved lifecycle state and never exports raw keys; the release signer works under eSec release policy, isolated in Z5.

## Supply-chain controls

Present: the organisation linked-issue policy is called through a reusable workflow pinned to a full commit SHA ([.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml)). Required by the design: allowlisted workflow files under the organisation workflow guard and approval gate, checksums, SBOM and provenance on release (end-to-end flow, "CI lanes" and stage 7; ADR-205; EI18).

## Controls present today (with paths)

| Control | Path |
| --- | --- |
| Reports go to a private advisory, not a public issue | [SECURITY.md](../../SECURITY.md), [docs/cvd-intake.md](../cvd-intake.md), [.well-known/security.txt](../../.well-known/security.txt) |
| `security.txt` must carry `Contact` and an unexpired RFC 3339 `Expires`; CI fails otherwise | [ci/check_docs.py](../../ci/check_docs.py) (`check_security_txt`), run by [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| Pull requests must link a closing issue | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml), [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md) |
| CRA reporting roles and clock are defined by role, not by name | [docs/cra-reporting.md](../cra-reporting.md), [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) |
| MCP surface policy (allowlisted servers, pinned versions, credential isolation, redaction, no implicit trust, command allowlists) as written guidance | [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) |

Controls in the current code home (eos) are documented in eos and summarised in [README.md](../../README.md); this set does not re-verify them.

## Controls the design requires

- Z1 runs no model or agent code, allows no unrestricted key export and keeps audit separately protected with no deletion (`architecture.md` §5.3; end-to-end flow authority table).
- Every eSec approval path is gated on `eos-trustd`, built on the eos ADR-012 provider (EI19).
- Approvals are bound to the actual arguments of agent and workflow requests, and the controller independently rechecks mode, sensor state, bounds, epoch and deadline (ADR-207 decision 2; EC14; EI09, EI14).
- Unauthenticated, replayed or invalid runtime events and models are rejected (EI09; EC10, EC11).
- Isolation claims require MPU, MMU, IOMMU, ACL or equivalent enforcement plus tests (ADR-207 decision 10).
- Factory, maintenance, release and runtime authorities stay separate, with negative tests (EI10; ADR-205).
- Z3 components enter a profile only with separate identity, tool allowlist, no ambient credentials, budgets and boundary tests (EI14).
- A component with open private P0 or P1 findings enters no profile until they are fixed or owner-accepted (ADR-207 decision 9; EI15).
- At least two CODEOWNERS per first-profile repository at G0 exit (`architecture.md` §2 "Owners"; OD-7).

## Current state

This repository provides the organisation's disclosure policy and its contact file, and checks the contact file in CI (paths in "Controls present today"). It holds no security code, keys or runtime trust components ([AGENTS.md](../../AGENTS.md)).

## Target state (v10.2.1)

eSec is the policy owner for ADR-207 and the Z1 owner: `eos-trustd` and `eos-auditd` (EI19), identity for the whole profile (ADR-207 decision 8), signing, enrolment, trust epoch and key policy (end-to-end flow stages 7, 8 and 11), with every control above verified by tests in allowlisted workflows.

## Gaps that are not security findings

These are design and ownership gaps, not security findings.

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The design names two different owners for release signing policy, and eSec is not a ratifier of the ADR that defines signing authority | ADR-205 decision 1: "Release signer under `.github` release rules"; end-to-end flow stage 7 and authority table: "Release signer under eSec release policy"; `architecture.md` §6.1: "a separate authority under eSec and release policy"; ADR-205 ratifier list does not include eSec | OD-11 (recorded in embeddedos-org/.github#44) |
| No CODEOWNERS file | No `CODEOWNERS` at the root, in `.github/` or in `docs/` | EI01 (OD-7) |
| No eSec policy documents for identity enrolment, trust epoch and keys | End-to-end flow stages 8 and 11; no such document under `docs/` | EI10 ([eSec#22](https://github.com/embeddedos-org/eSec/issues/22)) |

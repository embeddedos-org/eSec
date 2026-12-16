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
| Confidentiality of vulnerability reports, triage notes and CRA case references | Today | Held in GitHub private security advisories, not in this repository ([SECURITY.md](../../SECURITY.md); [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §4) |
| Names of CRA filing role-holders | Today | Kept in the private advisory template, not in public documents ([docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §5; [docs/cra-reporting.md](../cra-reporting.md)) |
| Integrity of security documents and CI | Today | `docs/`, `ci/`, `.github/` |
| Device identities and enrolment records | Target (Z1) | End-to-end flow authority table, "Identity enrolment"; flow F27 |
| Policy decisions and the audit log | Target (Z1) | End-to-end flow authority table, "Policy and audit"; flow F06, flow F07, flow F17 |
| Keys under Z1 key use; no raw key export | Target (Z1) | `architecture.md` §5.3; flow F29 |
| Trust epoch and keys for update | Target | End-to-end flow, stage 11; flow F19 |
| Release-signing policy | Target, owner undecided | OD-11 |

## Trust boundaries and zones (ADR-207)

**Today.** The repository runs no runtime component, so it occupies no runtime zone. Its only execution is CI on GitHub-hosted runners, which in ADR-207 terms is engineering and CI, zone Z5. The boundaries that exist are organisational: the public repository and issue tracker on one side, the private advisory channel on the other; contributors propose changes through pull requests, which the organisation linked-issue policy grades ([.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml)).

```mermaid
flowchart LR
  subgraph PUBLIC["Public"]
    REP["Reporter"]
    CONTRIB["Contributor pull requests"]
    ISS["Public issues"]
  end
  subgraph PRIVATE["Private channel"]
    ADV["Private security advisory"]
    TPL["Private advisory template: role-holders"]
  end
  subgraph Z5["Z5: GitHub Actions"]
    CI["ci.yml: docs check"]
    LI["linked-issue.yml: pinned policy call"]
  end
  subgraph REPO["eSec repository"]
    POL["SECURITY.md, security.txt, docs"]
  end
  REP -->|"report"| ADV
  REP -.->|"contact request only, no details"| ISS
  CONTRIB -->|"pull request"| CI
  CONTRIB -->|"pull request"| LI
  CI -->|"checks"| POL
  ADV --- TPL
```

**Target.** eSec owns zone Z1: "eSec trust, policy, key use and separately protected audit; no model or agent code; no unrestricted key export" (`architecture.md` §5.3). In `diagrams/06-runtime.mmd` it is node POL "eos-trustd: eSec trust policy Z1" inside the gateway subgraph, where Z1, Z2, Z3 and Z4 "have distinct identities". In `diagrams/04-hardware-authorization.mmd` the node SIGN ("Independent product release policy passes?") is the release-policy check whose owner is OD-11.

| Zone | Relation to eSec (target) | Flows | Source |
| --- | --- | --- | --- |
| Z1 | Owner: `eos-trustd`, `eos-auditd` | flow F06, flow F07, flow F17, flow F18, flow F27 | ADR-207; `architecture.md` §5.1 and §5.3 |
| Z2 | Requesters (operator API, workflow); recipients of scoped decisions | flow F06, flow F07, flow F08 | `diagrams/06-runtime.mmd` |
| Z3 | Agents, models, MCP: no path to Z1 key export or audit deletion | flow F29 (deny) | flow matrix |
| Z4 | Factory enrolment into Z1; maintenance approved from Z1 | flow F27, flow F18, flow F30 (deny) | end-to-end flow authority table |
| Z5 | Engineering and CI; signer isolated; this repository's CI | flow F24, flow F25, flow F31 (deny) | ADR-205; end-to-end flow |
| Z6 | Fleet: desired state via events only, never direct to policy | flow F22, flow F32 (deny) | `architecture.md` §5.1 |
| Z0 | Controller rechecks every request independently of the Z1 decision | flow F09, flow F28, flow F34 (deny) | ADR-207 decision 2 |

Target zone view (design requirement, not implemented):

```mermaid
flowchart TB
  Z5["Z5 engineering, CI, offline signing"] -->|"signed artifacts only"| Z4["Z4 maintenance and factory"]
  Z4 -->|"flow F27 enrolment"| Z1["Z1 eSec: identity, policy, keys, audit"]
  Z1 -->|"flow F18 maintenance approval"| Z4
  Z3["Z3 agents, models, apps"] -->|"flow F13 proposal only"| Z2["Z2 local services and workflow"]
  Z2 -->|"flow F06, F07 request with arguments"| Z1
  Z1 -->|"scoped decision"| Z2
  Z2 -->|"flow F09 validated request"| Z0["Z0 device controller and protection"]
  Z6["Z6 site, fleet, cloud"] -->|"flow F22 desired state via events"| Z2
  Z3 -.->|"flow F29 DENY"| Z1
```

## Forbidden flows to deny

The flow matrix marks flows F28 to F34 "forbidden" with authority "DENY". Each is a control the design requires; none can be implemented in this repository until Z1 code exists, and none is implemented today.

| Flow | Source to destination | Required control | eSec part | Negative acceptance (flow matrix) | Backlog |
| --- | --- | --- | --- | --- | --- |
| flow F28 | Z3 any to Z0 output/driver | Deny | A device command needs an eSec decision and a controller check (ADR-207 verification row 1) | Direct access negative test | EI09, EI14 |
| flow F29 | Z3 any to Z1 key export or audit delete | Deny | Primary owner: Z1 never exports raw keys and allows no audit deletion | No raw keys or audit deletion | EI19 |
| flow F30 | Z2 ordinary or Z3 any to Z4 activation/slot write | Deny | Maintenance approval comes only from the separate Z1 role (flow F18) | No maintenance access without separate role | EI10 |
| flow F31 | Z5 coding agent or CI identity to Z5 production signing key | Deny | Trust policy (register F06, HW32); policy owner OD-11 | Attempt to self-sign or self-approve rejected | EI10, EB:B13 |
| flow F32 | Z6 cloud/fleet to Z0 actuator | Deny | Fleet desired state passes through Z2 and Z1, never direct | Remote command bypass fails | EI09 |
| flow F33 | Z3 model worker to arbitrary network or device node | Deny unless an explicit separate contract exists | Isolation policy (register AO05, S2-34); MCP controls 1, 5 and 6 as written guidance | Sandbox negative test | EI14 |
| flow F34 | MQTT any topic to Z0 raw actuation | Deny without authenticated ingress checks | Authorization policy for ingress (register C07) | Broker ACK or retained command is not permission | EI09 |

## Identities, keys and signing

- Today: the repository holds no keys, performs no signing and publishes no release (no `release.yml`; 0 tags and 0 releases reported by the GitHub API on 2026-12-15 and 2026-12-16). The workflow files reference no repository secrets (`.github/workflows/`).
- Target (ADR-205): six separate authorities with separate credentials (drafting, evidence, protected generation, release signing, factory programming, field installation). Signing identities are not available to pull-request CI, and signing runs only in `release.yml` on tag push. No autonomous agent invokes signing or another irreversible operation.
- Target (end-to-end flow, authority table): `trustd` enrols a unique device identity in an approved lifecycle state and never exports raw keys (flow F27, flow F29); the release signer works under the release policy whose owner is OD-11, isolated in Z5.

## Supply-chain controls

Present: the organisation linked-issue policy is called through a reusable workflow pinned to a full commit SHA, with `policy_ref` pinned to the same SHA ([.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml)); the docs check has no third-party dependency ([ci/check_docs.py](../../ci/check_docs.py) imports only the standard library). Required by the design: allowlisted workflow files under the organisation workflow guard and approval gate; checksums, SBOM and provenance on release (end-to-end flow, "CI lanes" and stage 7; ADR-205; EI18); for the future provider, an exact pinned version with `NOTICE` and SBOM entries ([docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) §4).

## Controls present today (with paths)

| Control | Path |
| --- | --- |
| Reports go to a private advisory, not a public issue; the fallback issue carries no details | [SECURITY.md](../../SECURITY.md), [docs/cvd-intake.md](../cvd-intake.md), [.well-known/security.txt](../../.well-known/security.txt) |
| `security.txt` must carry `Contact` and an unexpired RFC 3339 `Expires`; CI fails otherwise | [ci/check_docs.py](../../ci/check_docs.py) (`check_security_txt`), run by [.github/workflows/ci.yml](../../.github/workflows/ci.yml); 3 unit tests in [ci/test_check_docs.py](../../ci/test_check_docs.py) |
| Pull requests must link a closing issue, graded by a reusable workflow pinned to a full commit SHA | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml), [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md) |
| CRA reporting roles and clock are defined by role, not by name | [docs/cra-reporting.md](../cra-reporting.md), [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) |
| MCP surface policy (controls 1 to 9) as written guidance | [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) |

Controls in the current code home (eos) are documented in eos and summarised in [README.md](../../README.md); this set does not re-verify them.

## Controls the design requires

- Z1 runs no model or agent code, allows no unrestricted key export and keeps audit separately protected with no deletion (`architecture.md` §5.3; end-to-end flow authority table; flow F29).
- Every eSec approval path is gated on `eos-trustd`, built on the eos ADR-012 provider (EI19).
- Approvals are bound to the actual arguments of agent and workflow requests, and the controller independently rechecks mode, sensor state, bounds, epoch and deadline (ADR-207 decision 2; flow F07; EC14; EI09, EI14).
- Unauthenticated, replayed or invalid runtime events and models are rejected (EI09; EC10, EC11).
- Flows F28 to F34 are denied, each with the negative test in the table above (flow matrix; register V1003).
- Isolation claims require MPU, MMU, IOMMU, ACL or equivalent enforcement plus tests (ADR-207 decision 10).
- Factory, maintenance, release and runtime authorities stay separate, with negative tests (EI10; ADR-205).
- Z3 components enter a profile only with separate identity, tool allowlist, no ambient credentials, budgets and boundary tests (EI14).
- A component with open private P0 or P1 findings enters no profile until they are fixed or owner-accepted (ADR-207 decision 9).
- At least two CODEOWNERS per first-profile repository at G0 exit (`architecture.md` §2 "Owners"; OD-7).

## Current state

This repository provides the organisation's disclosure policy, its contact file and the CRA reporting procedure, and checks the contact file in CI (paths in "Controls present today"). It holds no security code, keys or runtime trust components ([AGENTS.md](../../AGENTS.md)), and runs in no runtime zone.

## Target state (v10.2.1)

eSec is the policy owner for ADR-207 and the Z1 owner: `eos-trustd` and `eos-auditd` (EI19), identity for the whole profile (ADR-207 decision 8), enrolment, trust epoch and key policy (end-to-end flow stages 8 and 11), the deny side of flows F28 to F34 where Z1 takes part, and possibly the release-signing policy (OD-11), with every control above verified by tests in allowlisted workflows.

## Gaps that are not security findings

These are design and ownership gaps, not security findings.

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The owner of the release-signing policy is undecided, and `architecture.md` §6.1 still says signing uses "a separate authority under eSec and release policy" | ADR-205 decision 1; end-to-end flow stage 7 and authority table (now citing OD-11); `architecture.md` §6.1 | OD-11 |
| No CODEOWNERS file | No `CODEOWNERS` at the root, in `.github/` or in `docs/` | EI01 (OD-7) |
| No eSec policy documents for identity enrolment, trust epoch and keys | End-to-end flow stages 8 and 11; no such document under `docs/` | EI10 ([eSec#22](https://github.com/embeddedos-org/eSec/issues/22)) |
| The forbidden flows F28 to F34 have no eSec-side policy artefact; register V1003 (default-deny flow matrix, eos-specs/eSec) has no backlog item | Flow matrix rows F28 to F34; register V1003; no backlog item cites V1003 | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) ([README.md](README.md#gaps) gap 2) |
| No contract defines the Z1 decision, audit and enrolment records the controls above depend on | Contract index EC01 to EC19 | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) ([README.md](README.md#gaps) gap 1) |

# eSec: system overview

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Purpose and scope

eSec is the security framework of EmbeddedOS (EoS): security services above the boot chain and the home of the organisation's security policy ([README.md](../../README.md)). In the v10.2.1 design it is layer L4 Trust and the owner of trust zone Z1: policy, identity, keys, authorization, audit and receiver enforcement (`architecture.md` §1.2 and §5.3, ADR-207). It is the sole implementation home of the catalog cluster Trust/key/identity/policy and a co-home of Observability and Context fabric; 61 capability-register entries name it (see [README.md](README.md#design-flow-traceability)).

At a7e75ed the repository's scope is policy, process and one verification script. It has nine subsystems ([COMPONENT-DESIGN.md](COMPONENT-DESIGN.md)):

| Subsystem | Path | What it does today |
| --- | --- | --- |
| CVD policy | [SECURITY.md](../../SECURITY.md) | Disclosure policy for every embeddedos-org repository: private advisory channel, response targets, scope, safe harbour, supported versions |
| Security contact | [.well-known/security.txt](../../.well-known/security.txt) | RFC 9116 contact, expiry, language and policy fields |
| Security process and design documents | [docs/cvd-intake.md](../cvd-intake.md), [docs/cra-reporting.md](../cra-reporting.md), [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md), [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md), [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) | Intake template, CRA reporting triggers and runbook, crypto-provider evaluation, MCP hardening controls |
| Wiki mirror | [docs/wiki/](../wiki/Home.md) | Offline copy of the wiki pages |
| Docs check and its tests | [ci/check_docs.py](../../ci/check_docs.py), [ci/test_check_docs.py](../../ci/test_check_docs.py) | H1, link and `security.txt` checks; 13 unit tests |
| CI and pull-request policy | [.github/workflows/ci.yml](../../.github/workflows/ci.yml), [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml), [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md) | Runs the docs check; calls the organisation linked-issue policy |
| Machine-readable index | [llms.txt](../../llms.txt), [llms-full.txt](../../llms-full.txt) | Tool-facing index and concatenated docs |
| Repository metadata | [README.md](../../README.md), [AGENTS.md](../../AGENTS.md), [LICENSE](../../LICENSE), `.gitignore` | Status, scope, layout, agent notes, MIT licence |
| Architecture set | `docs/architecture/` | This document set |

## Out of scope

- Verified boot. It belongs to eBoot ([README.md](../../README.md), "Where it fits in EoS").
- Security code today. Crypto and security code live in `embeddedos-org/eos` (`services/crypto/`, `services/security/`, package verification in `services/pkg/eos_pkg.c`), as [README.md](../../README.md) "Status" states. This repository is deliberately not a mirror of them. The paths were checked read-only on eos master on 2026-12-15 during the first pass; this pass did not re-check them.
- Legal advice. The CRA documents are operational runbooks ([docs/cra-reporting.md](../cra-reporting.md), "What this page is not"; [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §6).
- Third-party dependency vulnerabilities themselves; reporters take those upstream ([SECURITY.md](../../SECURITY.md), "Scope").

## Context diagram

```mermaid
flowchart LR
  REP["Reporter (outside the organisation)"] -->|"private advisory, intake template"| ESEC["eSec repository: CVD policy, contact, runbooks, docs check"]
  ESEC -->|"CVD policy and intake for all repositories"| ORG["embeddedos-org repositories"]
  ESEC -->|"CRA early warning, notification, final report"| ENISA["ENISA single reporting platform"]
  KEV["CISA KEV catalog via embeddedos-stack KEV gate"] -->|"standing trigger"| ESEC
  EOS["eos: services/crypto, services/security (current code home)"] -.->|"move proposed in eSec#5"| ESEC
  GH[".github: linked-issue policy workflow, design package"] --> ESEC
  ESEC -.->|"target: flow F06, F07 decisions; flow F17 audit"| GW["Gateway units Z2 (target)"]
  ESEC -.->|"target: flow F27 enrolment, flow F18 maintenance approval"| Z4["Factory and maintenance Z4 (target)"]
  ESEC -.->|"target: trust epoch and keys, stage 11"| BOOT["eBoot, eFirmware (target)"]
```

Solid edges exist today as written policy or process; dashed edges are target or proposed. The KEV edge is a process input described in [docs/cra-reporting.md](../cra-reporting.md), "The trigger"; the KEV gate document itself lives in embeddedos-stack and is not verified here.

## Deployment or build targets

None. There is no build manifest and no source code ([AGENTS.md](../../AGENTS.md), "Build / test / lint"). The only executable artefacts are two Python 3 standard-library scripts: [ci/check_docs.py](../../ci/check_docs.py), run by [.github/workflows/ci.yml](../../.github/workflows/ci.yml), and [ci/test_check_docs.py](../../ci/test_check_docs.py), which CI does not run. Releases: none (no `release.yml`; 0 tags and 0 releases reported by the GitHub API on 2026-12-15 and again on 2026-12-16).

The design gives eSec two deployable target units, `eos-trustd` (identity and policy) and `eos-auditd` (audit), both zone Z1, both "No implementation" (`architecture.md` §5.1; EI19), and a share of an optional third, `eos-mcpd` (eFlow/eSec, Z3 boundary, EI14).

## Current state

- Policy and documentation only; the README states "This repository holds no security code yet (Planned)" ([README.md](../../README.md), "Status").
- The organisation-wide disclosure process runs through this repository: a private advisory on eSec is the preferred channel for every repository ([SECURITY.md](../../SECURITY.md), "Reporting a vulnerability"; [.well-known/security.txt](../../.well-known/security.txt) `Contact`).
- The `security.txt` contact is machine-checked on every push and pull request to `master`: mandatory fields, RFC 3339 `Expires`, not expired ([ci/check_docs.py](../../ci/check_docs.py) `check_security_txt`).
- The proposed provider replacement (Mbed TLS through PSA Crypto, eos ADR-012, status Proposed) is evaluated in [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md).
- Whether code moves here is open in [eSec#5](https://github.com/embeddedos-org/eSec/issues/5).
- No implementation of zone Z1 exists anywhere in the organisation (`architecture.md` §5.3; ADR-207 context).

## Target state (v10.2.1)

- eSec owns L4 Trust and zone Z1; implementation stays in eos until eSec move criteria are met (ADR-207 decision 3).
- Z1 base units `eos-trustd` and `eos-auditd`, each with an owner, backup, zone and first design record, built on the eos ADR-012 provider; every "eSec approval" path is gated on `eos-trustd` (EI19).
- Identity is delegated to eSec; no repository-local identity authority in EoS profiles (ADR-207 decision 8, EI21).
- eSec decides flow F06 and flow F07, receives flow F17 and flow F27, issues flow F18, owns the trust epoch in flow F19, and is the primary owner of the forbidden flow F29 (flow matrix; end-to-end flow authority table).
- eSec is target owner of identity enrolment policy (stage 8) and trust epoch and keys (stage 11). Ownership of the release-signing policy (stage 7) is open decision OD-11.
- Authenticated runtime events and model admission (EI09), separated authorities (EI10), agent containment (EI14), application package lifecycle (EI32, co-owner).
- The full eight-file set replaces this short variant when code lands (EI17).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Move criteria for eSec issue 5 are not recorded, and the proposal text the issue cites is not in the repository | ADR-207 ratification table (eSec consequence: "move criteria for eSec issue 5"); issue #5 body cites `docs/merge-proposal.md`, which does not exist at this commit; the README still calls the move "an open proposal" | [eSec#5](https://github.com/embeddedos-org/eSec/issues/5) |
| Zone Z1 has no implementation and no first design record | No source code ([AGENTS.md](../../AGENTS.md)); EI19 acceptance: "Each unit has a first design record in the owning repository's docs/architecture" | EI19 ([eos#629](https://github.com/embeddedos-org/eos/issues/629)) |
| The organisation-wide CVD and CRA role this repository performs has no home in the design | [SECURITY.md](../../SECURITY.md) "Scope"; register C09 owner; end-to-end flow stage 12 | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) ([README.md](README.md#gaps) gap 4) |
| Twenty eSec-owned register entries have no backlog item or unit | [README.md](README.md#design-flow-traceability) | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) ([README.md](README.md#gaps) gap 2) |

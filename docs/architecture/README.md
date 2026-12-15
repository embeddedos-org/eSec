# eSec: architecture document set

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

This directory holds the architecture of eSec in the eight-file layout of the organisation [architecture template](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture-template.md). The [adoption map](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/adoption-map.md) assigns eSec the **short variant now, full set when code lands (EI17)**, because this repository holds policy and documentation but no security code. Each file is therefore brief, but keeps every required heading.

## Role in the ecosystem

| Item | Value | Source |
| --- | --- | --- |
| Adoption-map role | Security policy (implementation lives in eos today) | adoption map, eSec row |
| Runtime layer | L4 Trust: eSec policy, identity, keys, authorization, audit and receiver enforcement | `architecture.md` §1.2 |
| Trust zone (target) | Z1 identity, policy, keys and audit | ADR-207, `architecture.md` §5.3 |
| Operational domain | A (assurance and lifecycle) | ADR-207 context |
| End-to-end stages that name eSec | 7 Release (signing policy, target owner), 8 Factory and provisioning (identity enrolment policy, target owner), 9 Deploy (`trustd`, `auditd`, target), 10 Operate (policy, identity, audit, target), 11 Update and recovery (trust epoch and keys, target) | [end-to-end flow](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md) |

What the repository contains today is described in [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md). In short: the organisation-wide coordinated vulnerability disclosure policy ([SECURITY.md](../../SECURITY.md)), an RFC 9116 contact file ([.well-known/security.txt](../../.well-known/security.txt)), security documents under `docs/`, and a docs check ([ci/check_docs.py](../../ci/check_docs.py)). The security code that eSec is meant to own lives in `embeddedos-org/eos` under `services/crypto/` and `services/security/` ([README.md](../../README.md), "Status").

## Audited maturity

**Experimental** (Phase 1 audit, 2026-12-15, as printed in the adoption map). This set makes no claim beyond that level.

## Document index

| File | Content |
| --- | --- |
| [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | Purpose, scope, context diagram, current and target state |
| [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) | Repository parts today; target Z1 units `eos-trustd` and `eos-auditd` |
| [DATA-FLOW.md](DATA-FLOW.md) | Disclosure reports, docs-check inputs, target policy and audit records (EC10, EC11, EC14, EC17) |
| [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Tooling pins, organisation repositories consumed and consuming |
| [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Docs check, CI, linked-issue policy, place in end-to-end stages |
| [ERROR-HANDLING.md](ERROR-HANDLING.md) | Docs-check exit codes; target status and error model (EC17, ADR-208) |
| [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Assets, trust boundaries, controls present and required |

## Organisation ADRs to ratify or reference

| ADR | Relation | Ratification status in this repository |
| --- | --- | --- |
| [ADR-207](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md) runtime domains, trust zones and local control authority | **R** (policy). Consequence for eSec: policy owner; move criteria for eSec issue 5; `trustd` and `auditd` design on the eos ADR-012 provider | Not ratified. `decisions/RATIFY-ADR-207.md` does not exist at this commit; the repository has no `decisions/` directory |
| [ADR-205](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-205-separate-draft-evidence-generation-signing-and-field-authority.md) separate drafting, evidence, generation, signing, manufacturing and field authority | Cited only. eSec is not a listed ratifier, although the end-to-end flow names eSec as target owner of signing and enrolment policy (see [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md), gaps) | No record required by the adoption map |
| [ADR-208](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-208-typed-evidence-per-target-operation-and-artifact.md) typed evidence per target, operation and artifact | Cited for evidence rules | No record required by the adoption map |

## Contracts produced and consumed

From the [contract index](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/contracts/contract-index.csv). eSec has no code, so it produces and consumes nothing today; the roles below are target roles.

| Contract | eSec role (target) | Current state |
| --- | --- | --- |
| EC11 Model bundle and task | Co-authority with eAI and eLLM ("eAI/eLLM + eSec"); signature verified on load | No eSec artifact |
| EC14 Agent and context | Consumer (with gateway units); approval bound to arguments | No eSec artifact; the contract has no schema (`current_schema_ref` is "none") |
| EC10 Observation / request / result | Through gateway units (`eos-trustd`, `eos-auditd`) | No eSec artifact |
| EC17 Status/error | Producer, as every runtime component is | No eSec artifact |

## Backlog items owned, with their GitHub issues

| Item | Title | GitHub issue |
| --- | --- | --- |
| EI03 | Hardware rights and generation-scope admission (co-owner) | [ePhysicalAI-PCB-Hardware-Designs#150](https://github.com/embeddedos-org/ePhysicalAI-PCB-Hardware-Designs/issues/150) |
| EI09 | Authenticated runtime events, model admission, context | [eSec#21](https://github.com/embeddedos-org/eSec/issues/21) |
| EI10 | Separated build/maintenance/factory/runtime authorities | [eSec#22](https://github.com/embeddedos-org/eSec/issues/22) |
| EI14 | Optional agent/site/enterprise profile containment (co-owner) | [eFlow#30](https://github.com/embeddedos-org/eFlow/issues/30) |
| EI17 | Architecture doc set wave 1 (co-owner) | [ebuild#571](https://github.com/embeddedos-org/ebuild/issues/571) |
| EI19 | Gateway base units (co-owner) | [eos#629](https://github.com/embeddedos-org/eos/issues/629) |

Related, not owned: EI15 G0 security track via private advisories ([.github#56](https://github.com/embeddedos-org/.github/issues/56)).

## Repository-local ADRs

None. The repository has no ADR directory at this commit. The cryptographic provider decision that governs the code eSec would own is eos ADR-012 (status Proposed, in `embeddedos-org/eos` `docs/adr/`), evaluated in [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md).

## Organisation design

- Package: [docs/ecosystem](https://github.com/embeddedos-org/.github/tree/master/docs/ecosystem)
- End-to-end flow: [end-to-end-flow.md](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md)
- Adoption issue: [eSec#23](https://github.com/embeddedos-org/eSec/issues/23)
- Backlog issues: [EI03](https://github.com/embeddedos-org/ePhysicalAI-PCB-Hardware-Designs/issues/150), [EI09](https://github.com/embeddedos-org/eSec/issues/21), [EI10](https://github.com/embeddedos-org/eSec/issues/22), [EI14](https://github.com/embeddedos-org/eFlow/issues/30), [EI17](https://github.com/embeddedos-org/ebuild/issues/571), [EI19](https://github.com/embeddedos-org/eos/issues/629)

## How to keep the set current

1. When a change touches policy, CI or the docs check, update the affected file and its "Last verified against" line.
2. When security code lands in this repository (eSec issue 5), move from the short variant to the full set (EI17).
3. Run `python3 ci/check_docs.py`; it scans every Markdown file under `docs/`, including this directory, for one H1 per file and resolvable relative links.
4. Never add security finding details to these files (EI15).

```mermaid
flowchart LR
  ORG["Organisation design package (.github)"] --> SET["eSec docs/architecture (this set)"]
  SET --> SO["SYSTEM-OVERVIEW"]
  SET --> CD["COMPONENT-DESIGN"]
  SET --> DF["DATA-FLOW"]
  SET --> DG["DEPENDENCY-GRAPH"]
  SET --> EF["EXECUTION-FLOW"]
  SET --> EH["ERROR-HANDLING"]
  SET --> SA["SECURITY-ARCHITECTURE"]
  ISSUE["Adoption issue eSec#23"] --> SET
```

## Gap tracking

The gaps in this set that no existing backlog item covered are tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) (one checklist; P1 gaps have their own linked issues). Organisation-level gaps found in the same pass became backlog items EI27 to EI35 in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| ADR-207 ratification record and ADR directory are absent | No `decisions/` directory at this commit; ADR-207 ratification table names `decisions/RATIFY-ADR-207.md` for eSec; EI17 acceptance requires an ADR directory | EI17 ([ebuild#571](https://github.com/embeddedos-org/ebuild/issues/571)), [eSec#23](https://github.com/embeddedos-org/eSec/issues/23) |
| No CODEOWNERS file, and the adoption-map owner role ("eos security maintainers (implementation) plus eSec (policy)") is not recorded in the repository | No `CODEOWNERS` at the root, in `.github/` or in `docs/`; `architecture.md` §2 "Owners" says G0 exit needs two CODEOWNERS per first-profile repository | EI01 (OD-7) |
| README places eSec as a "services-tier component (Assurance domain)"; v10.2.1 places it at L4 Trust, zone Z1 | [README.md](../../README.md) "Where it fits in EoS"; `architecture.md` §1.2 and §5.3 | [eSec#23](https://github.com/embeddedos-org/eSec/issues/23) |

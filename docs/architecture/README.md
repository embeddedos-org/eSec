# eSec: architecture document set

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

This directory holds the architecture of eSec in the eight-file layout of the organisation [architecture template](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture-template.md). The [adoption map](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/adoption-map.md) assigns eSec the **short variant now, full set when code lands (EI17)**, because this repository holds policy, process documents and one docs check, but no security code. Template rule 7 makes the variant a minimum, not a ceiling: every subsystem the repository actually has is described here at the depth its files support, and every responsibility the design gives eSec is traced, including the ones with no implementation.

## Role in the ecosystem

| Item | Value | Source |
| --- | --- | --- |
| Adoption-map role | Security policy (implementation lives in eos today) | adoption map, eSec row |
| Runtime layer | L4 Trust: eSec policy, identity, keys, authorization, audit and receiver enforcement | `architecture.md` §1.2, L4 row |
| Trust zone (target) | Z1: eSec trust, policy, key use and separately protected audit; no model or agent code; no unrestricted key export | ADR-207 context; `architecture.md` §5.3 |
| Operational domain | A (assurance and lifecycle) | ADR-207 context |
| Catalog clusters | Trust/key/identity/policy (sole home); Observability (with eos and eObserve); Context fabric (with eDB and eFlow); service family C security; family E observability (adapters) | [component catalog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/component-catalog.md) |
| Register entries naming eSec as owner or co-owner | 61 (see [Design-flow traceability](#design-flow-traceability)) | [capability register](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/capability-register.md) |
| End-to-end stages that name eSec | 7 Release (signing-policy owner undecided between `.github` and eSec, OD-11); 8 Factory and provisioning (identity enrolment policy, target owner); 9 Deploy (`trustd`, `auditd`, target); 10 Operate (policy, identity, audit, target); 11 Update and recovery (trust epoch and keys, target) | [end-to-end flow](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md), stage tables |
| Organisation-wide role it performs today | Coordinated vulnerability disclosure (CVD) policy and intake channel for every embeddedos-org repository; EU Cyber Resilience Act (CRA) reporting runbooks | [SECURITY.md](../../SECURITY.md), "Scope"; [docs/cra-reporting.md](../cra-reporting.md) |

The last row is not placed anywhere in the organisation design; see gap 4 below and [EXECUTION-FLOW.md](EXECUTION-FLOW.md).

## Audited maturity

**Experimental** (Phase 1 audit, 2026-12-15, as printed in the adoption map). This set makes no claim beyond that level. The security code eSec is meant to own lives in `embeddedos-org/eos` under `services/crypto/` and `services/security/` ([README.md](../../README.md), "Status"); its maturity words come from eos's own status table and this set does not re-verify them.

## Document index

| File | Content |
| --- | --- |
| [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | Purpose, scope, context diagram, the nine subsystems, target L4 and Z1 role |
| [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) | One subsection per subsystem (path, responsibility, interface, structure, dependencies, tests); docs-check internals; target Z1 units |
| [DATA-FLOW.md](DATA-FLOW.md) | Report, contact, docs-check and CRA data objects; flow-matrix rows flow F06, F07, F12, F17, F18, F19, F24, F25 and F27 with required authority and negative acceptance |
| [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Python standard-library modules, action and reusable-workflow pins, organisation repositories consumed and consuming |
| [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Docs check, unit tests, CI jobs, linked-issue policy, CVD and CRA sequences; place in diagrams 05, 07 and 08 and in stages 7 to 12 |
| [ERROR-HANDLING.md](ERROR-HANDLING.md) | Exact docs-check messages and exit codes; pass, fail and not run (ADR-208); target EC17 model |
| [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Assets, boundaries, zone Z1 and its neighbours (ADR-207), forbidden flows F28 to F34 as required controls, controls present with paths |

### Subsystem coverage

Subsystems found with `git ls-files` at a7e75ed (32 tracked files; no vendored, generated or third-party content).

| Subsystem | Path | Where described | Status |
| --- | --- | --- | --- |
| CVD policy | [SECURITY.md](../../SECURITY.md) | [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#cvd-policy), [DATA-FLOW.md](DATA-FLOW.md), [EXECUTION-FLOW.md](EXECUTION-FLOW.md#coordinated-disclosure) | Described; not placed in the design (gap 4) |
| Security contact | [.well-known/security.txt](../../.well-known/security.txt) | [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#security-contact), [ERROR-HANDLING.md](ERROR-HANDLING.md) | Described |
| Security process and design documents | `docs/cvd-intake.md`, `docs/cra-reporting.md`, `docs/cra-incident-reporting-runbook.md`, `docs/mbedtls-evaluation.md`, `docs/mcp-hostile-protocol-hardening.md` | [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#security-process-and-design-documents); reconciled in [Repository-local ADRs and design documents](#repository-local-adrs-and-design-documents) | Described; in-repo inconsistencies (gap 6) |
| Wiki mirror | `docs/wiki/` (6 files) | [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#wiki-mirror) | Described; superseded snapshot ([eSec#25](https://github.com/embeddedos-org/eSec/issues/25)) |
| Docs check and its tests | [ci/check_docs.py](../../ci/check_docs.py), [ci/test_check_docs.py](../../ci/test_check_docs.py) | [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#docs-check-and-its-tests), [ERROR-HANDLING.md](ERROR-HANDLING.md), [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Described |
| CI and pull-request policy | `.github/workflows/ci.yml`, `.github/workflows/linked-issue.yml`, `.github/PULL_REQUEST_TEMPLATE.md` | [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#ci-and-pull-request-policy), [EXECUTION-FLOW.md](EXECUTION-FLOW.md), [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Described |
| Machine-readable index | [llms.txt](../../llms.txt), [llms-full.txt](../../llms-full.txt) | [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#machine-readable-index) | Described |
| Repository metadata | [README.md](../../README.md), [AGENTS.md](../../AGENTS.md), [LICENSE](../../LICENSE), `.gitignore` | [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#repository-metadata) | Described |
| Architecture set | `docs/architecture/` (this directory) | This file | Described |

Before this pass the set named eight of the nine subsystems in one component table and gave none of them its own subsection; repository metadata was not described.

## Design-flow traceability

How the organisation design flows reach this repository. "Not implemented" means no file at a7e75ed carries the responsibility; the last column names the backlog item that is meant to deliver it, or the gap in this file that records that nothing does. The repository has no source directory and no build manifest ([AGENTS.md](../../AGENTS.md), "Build / test / lint"), so every runtime row is "not implemented". Register entries are listed one per row; "flow Fnn" means a [flow-matrix](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/flow-matrix.csv) row, and a bare "F06" means register entry F06 (Code signing).

```mermaid
flowchart LR
  subgraph DESIGN["Organisation design v10.2.1"]
    CAT["Catalog: Trust/key/identity/policy, Observability, Context fabric"]
    REG["Register: 61 entries name eSec"]
    FLOW["Flow matrix: flow F06, F07, F17, F18, F19, F27; deny F28 to F34"]
    DIA["Diagram 06 POL; baseline 04 T and A"]
  end
  subgraph TODAY["eSec at a7e75ed"]
    CVD["SECURITY.md, security.txt, cvd-intake.md"]
    CRA["CRA runbooks"]
    EVAL["mbedtls-evaluation.md, mcp-hostile-protocol-hardening.md"]
    CHK["ci/check_docs.py"]
  end
  CAT -.->|"no implementation"| TODAY
  REG -->|"C09 intake: partial"| CVD
  REG -->|"E10 runbook: partial"| CRA
  REG -.->|"C10, J12, AO05: design input only"| EVAL
  FLOW -.->|"no implementation"| TODAY
  DIA -.->|"no implementation"| TODAY
  CHK -->|"keeps the intake contact valid"| CVD
```

| Kind | Item | eSec role in the design | Status | Evidence or reason |
| --- | --- | --- | --- | --- |
| Catalog cluster | Trust/key/identity/policy | Sole implementation home: scoped identity and operation to decision or key-use handle | not implemented | No source in the repository ([AGENTS.md](../../AGENTS.md)); planned scope only ([README.md](../../README.md), "What eSec is meant to own"); EI19, eSec#5 |
| Catalog cluster | Observability | Separate audit and redaction (with eos, eObserve) | not implemented | No audit or redaction code; EI19 (`eos-auditd`); redaction tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) (gap 2) |
| Catalog cluster | Context fabric | Permission filtering of bounded views (with eDB, eFlow) | not implemented | No code; EI09 |
| Catalog cluster | Agent/MCP | Not named (home eVera/eFlow); `eos-mcpd` is eFlow/eSec in `architecture.md` §5.1 | not applicable (policy input exists) | Written controls 1 to 9 in [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md); EI14 |
| Catalog cluster | Build/SDK/CI | Not named | not applicable | The repository consumes the `.github` linked-issue workflow only ([.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml)) |
| Catalog family | C security; E observability (adapters) | C maps to eSec; E maps to eos/eSec/eDB adapters | not implemented | Catalog "Mapping the 12 service families"; no code |
| Register | A05 TLS service | eSec policy; platform TLS adapter | not implemented | No TLS policy file; provider capability noted in [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) §2; no backlog item (gap 2) |
| Register | B02 Provisioning service | eSec enrollment | not implemented | EI10, EI19 |
| Register | B07 Remote diagnostics | eSec scoped authorization | not implemented | No backlog item (gap 2) |
| Register | B10 Device retirement | eSec credential revocation | not implemented | Linked to V1022; EI10 |
| Register | C01 Public key infrastructure | eSec; selected PKI provider | not implemented | No backlog item (gap 2) |
| Register | C02 Identity management | eSec; selected IAM provider | not implemented | EI19; EI21 (identity delegated to eSec) |
| Register | C03 Certificate lifecycle | eSec certificate lifecycle | not implemented | No backlog item (gap 2) |
| Register | C04 Secrets manager | eSec secret references; platform key store | not implemented | Keystore code is in eos ([README.md](../../README.md), "Status"); no backlog item (gap 2) |
| Register | C05 Hardware security | eSec hardware trust adapter; eos/HAL | not implemented | Planned "TPM / secure element / HSM adapters" ([README.md](../../README.md)); no backlog item (gap 2) |
| Register | C06 Attestation | eSec attestation adapter | not implemented | No backlog item (gap 2) |
| Register | C07 Authorization | eSec policy; receiver-side enforcement | not implemented | EI19 (`eos-trustd`), EI09 |
| Register | C08 Security monitoring | eSec + observability; operations | not implemented | G9 entry; no backlog item before G9 |
| Register | C09 Vulnerability management | Not named: owner ".github/ebuild; security maintainers" | partial (issue intake only) | Intake: [SECURITY.md](../../SECURITY.md), [docs/cvd-intake.md](../cvd-intake.md), [.well-known/security.txt](../../.well-known/security.txt); dependency inventory and release trace are not here; owner mismatch (gap 4) |
| Register | C10 Cryptographic provider | eSec; eos/services/crypto; upstream provider | not implemented here | Code in eos ([README.md](../../README.md)); evaluation in [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md); eSec#5, EI19 |
| Register | C11 Secure provisioning | eSec with manufacturing process | not implemented | EI10 |
| Register | C12 Audit service | eSec + eDB audit sink | not implemented | EI19 (`eos-auditd`) |
| Register | D03 Secure storage | eSec + eos storage | not implemented | Planned "Secure storage" ([README.md](../../README.md)); no backlog item (gap 2) |
| Register | D10 Data lifecycle | eSec data policy (with eDB) | not implemented | No backlog item (gap 2) |
| Register | E06 Crash reporting | eSec redaction | not implemented | No backlog item (gap 2) |
| Register | E10 Incident management | eSec + support; eFlow | partial (runbook written, not exercised) | [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §4 and §5; no exercise record in the repository: not verified |
| Register | F06 Code signing | eSec trust policy (with release engineering) | not implemented | OD-11, EI10 |
| Register | G10 Permissions manager | eSec; OS-native sandbox | not implemented | EI14 covers agent containment only |
| Register | H02 Automotive diagnostics | eSec authorization | not implemented | G9 domain entry; no domain package selected |
| Register | I05 API gateway | gateway API + eSec | not implemented | EI19 (`eos-apid` owner TBD) |
| Register | I06 Cloud identity | eSec IAM provider | not implemented | G9; eFleet deferred |
| Register | I10 Remote command service | eSec (with eFleet adapter, controller) | not implemented | G9; eFleet deferred |
| Register | J12 AI security | eAI + eSec + release engineering | not implemented | EI09 (model admission), EI14; written guidance in [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) |
| Register | K01 Organization management | eSec (with eFleet tenant layer) | not implemented | G9; eFleet deferred |
| Register | K02 Enterprise SSO | eSec IAM provider | not implemented | G9 |
| Register | K03 Policy management | eSec policy; eFleet distribution | not implemented | G9 |
| Register | K06 Compliance management | eSec (with `.github`/stack evidence ledger) | not implemented | CRA documents are runbooks, not an evidence export ([docs/cra-reporting.md](../cra-reporting.md), "What this page is not") |
| Register | L10 Manufacturing provisioning | eSec enrollment | not implemented | EI10 |
| Register | S2-01 eDM | eSec enrollment | not implemented | EI10, EI19 |
| Register | S2-03 eIAM | eSec, IAM provider, policy | not implemented | EI19, EI21 |
| Register | S2-04 eCA | eSec, PKI provider, certificate lifecycle | not implemented | No backlog item (gap 2) |
| Register | S2-05 eGateway | gateway API + eSec | not implemented | EI19 |
| Register | S2-06 eObserve | eSec redaction | not implemented | No backlog item for redaction (gap 2) |
| Register | S2-07 eVault | eSec secret references, hardware trust adapter | not implemented | No backlog item (gap 2) |
| Register | S2-13 eStorage | eSec + eos storage; eSec data policy | not implemented | No backlog item (gap 2) |
| Register | S2-19 eConfig | eSec policy | not implemented | G9 |
| Register | S2-20 eAPI | gateway API + eSec | not implemented | EI19 |
| Register | S2-24 eDebug | eSec (with eos diagnostics) | not implemented | Maintenance authority under EI10 |
| Register | S2-30 eCompliance | eSec (with evidence ledger) | not implemented | Same as K06 |
| Register | S2-31 eSecurity | eSec policy, monitoring | not implemented | EI19, EI09 |
| Register | S2-32 eHSM | eSec hardware trust adapter | not implemented | No backlog item (gap 2) |
| Register | S2-33 eAttest | eSec attestation adapter | not implemented | No backlog item (gap 2) |
| Register | S2-34 eFirewall | eSec + host network policy | not implemented | No backlog item (gap 2) |
| Register | S2-35 eIDS | eSec + observability | not implemented | G9 |
| Register | S2-36 eAudit | eSec + eDB audit sink | not implemented | EI19 |
| Register | S2-38 ePolicy | eSec policy; receiver enforcement | not implemented | EI19 |
| Register | S2-39 ePrivacy | eSec + eDB privacy policy | not implemented | No backlog item (gap 2) |
| Register | S2-40 eIdentity | eSec, IAM provider | not implemented | EI19, EI21 |
| Register | S2-52 eIoT | eSec enrollment | not implemented | EI10, EI19 |
| Register | HW17 Factory identity and debug lifecycle | eSec with hardware | not implemented | EI10 |
| Register | HW19 Security epoch / data migration | eSec with eBoot, eDB | not implemented | EI10 (stage 11 trust epoch) |
| Register | HW32 Separation of dev and production authority | eSec with `.github`, ebuild | not implemented | EI10, OD-11 |
| Register | AO03 Scoped memory and data rights | eSec with eDB | not implemented | EI09 |
| Register | AO05 Agent and worker isolation | eSec/platform | not implemented | EI14; written guidance in [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) |
| Register | AO08 Continuous controlled threat validation | eSec/EoSim | not implemented | No backlog item (gap 2) |
| Register | V1003 Default-deny flow matrix | eSec with eos-specs (not created, OD-4) | not implemented here | The matrix exists only in the design package; no eSec policy file or negative test; no backlog item (gap 2) |
| Register | V1022 Factory/repair/retirement traceability | eSec with hardware | not implemented | EI10 |
| Register | V1033 Standards applicability | Not named (security/release/domain role) | not applicable | CRA runbooks are operational inputs, not a standards mapping |
| Register | V1040 Irreversible security state and rollback ordering | eSec with eBoot, eFirmware | not implemented | EI10 |
| Flow | flow F06 Z2 operator API to Z1 trustd (authorize) | Decider | not implemented | EI19; no contract row (gap 1) |
| Flow | flow F07 Z2 workflowd to Z1 trustd (authorize) | Decider | not implemented | EI19, EI09, EI14; no contract row (gap 1) |
| Flow | flow F08 operator API/workflowd to deviced | Its decision is the "current decision" carried | not implemented | Depends on flow F06 and flow F07 |
| Flow | flow F12 Z2 state/context to Z3 agent | Access check at retrieval, redaction (context fabric) | not implemented | EI09 |
| Flow | flow F13 Z3 agent/MCP adapter to Z2 workflowd | Not a party | not applicable | Policy input: controls 1 to 9 in [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) |
| Flow | flow F17 producer to Z1 auditd (audit) | Receiver | not implemented | EI19; no contract row (gap 1) |
| Flow | flow F18 Z1 authorized operator to Z4 updated | Source of maintenance approval | not implemented | EI10 |
| Flow | flow F19 Z6 artifact service to Z4 updated | Trust epoch owner | not implemented | EI10; stage 11 |
| Flow | flow F24 Z5 CI to independent signer | Signing-policy owner if OD-11 picks eSec | not implemented | OD-11 |
| Flow | flow F25 signer to Z6 artifact service | Same | not implemented | OD-11 |
| Flow | flow F27 Z4 factory role to Z1 enrollment | Receiver (`trustd` enrolment) | not implemented | EI10, EI19; no contract row (gap 1) |
| Flow (deny) | flow F28 Z3 to Z0 output/driver | Decision layer in front of the controller | not implemented | ADR-207 verification row 1 (eFlow and eos `ci.yml`) |
| Flow (deny) | flow F29 Z3 to Z1 key export or audit delete | Primary owner | not implemented | EI19 |
| Flow (deny) | flow F30 Z2/Z3 to Z4 activation | Holds the separate maintenance role | not implemented | EI10 |
| Flow (deny) | flow F31 coding agent/CI to production signing key | Trust policy (F06, HW32) | not implemented | EI10, OD-11 |
| Flow (deny) | flow F32 Z6 to Z0 actuator | Decision layer | not implemented | EI09 |
| Flow (deny) | flow F33 Z3 model worker to arbitrary node | Isolation policy (AO05) | not implemented | EI14 |
| Flow (deny) | flow F34 MQTT to Z0 raw actuation | Authenticated ingress policy | not implemented | EI09 |
| Diagram | `diagrams/06-runtime.mmd` node POL "eos-trustd: eSec trust policy Z1" | Owner | not implemented | EI19 |
| Diagram | `diagrams/02-ownership-and-dependencies.mmd` node RT (eos, eBoot, eFirmware, eNet, eIPC, eSec) | Runtime contract consumer feeding BUILD | not implemented | eSec produces no build input ([AGENTS.md](../../AGENTS.md)) |
| Diagram | `diagrams/00-end-to-end-flow.mmd` nodes REL, S8, S10, S11 | Signer policy (OD-11), enrolment, trust zones, trust epoch | not implemented | Stage rows below |
| Diagram | `diagrams/00-end-to-end-flow.mmd` node S12 "Feedback and change" | Not named | partial | Private security reports arrive through [SECURITY.md](../../SECURITY.md); gap 4 |
| Diagram | `diagrams/04-hardware-authorization.mmd` node SIGN | Release policy owner (OD-11) | not implemented | OD-11 |
| Diagram | `diagrams/05-build-dag.mmd` node APPROVE | Signature policy (OD-11) | not implemented | OD-11; no eSec build node |
| Diagram | `diagrams/07-update-feedback.mmd` nodes ISSUE, APPROVE, COMP | Private triage path; release signature; trust epoch | partial (ISSUE only) | CVD path in [SECURITY.md](../../SECURITY.md); the diagram has no private path (gap 4) |
| Diagram | `diagrams/08-qualification-lanes.mmd` nodes E0, E2 | G0 security track host; G3 and G4 trust | partial (E0 only) | Org advisory channel in [SECURITY.md](../../SECURITY.md); EI15 holds findings in affected repositories; E2: EI09, EI10, EI19 |
| Diagram | `baseline/diagrams/01-system.mmd` node T "Trust policy Z1" | Owner | not implemented | EI19 |
| Diagram | `baseline/diagrams/04-daemon-readiness.mmd` nodes T eos-trustd, A eos-auditd | Owner | not implemented | EI19 |
| Diagram | `baseline/diagrams/07-engineering.mmd` node K "Independent signer" | Policy owner (OD-11) | not implemented | OD-11 |
| Diagram | `diagrams/01`, `03`, `09`; `baseline/diagrams/02`, `03`, `05`, `06`, `08` | No eSec node | not applicable | Checked 2026-12-16 |
| Stage | 1 to 6 | Not named | not applicable | The G0 gate lists EI15; eSec hosts the org advisory channel only |
| Stage | 7 Release | Signing-policy owner undecided | not implemented | OD-11; no `release.yml` in `.github/workflows/` |
| Stage | 8 Factory and provisioning | Identity enrolment policy (target) | not implemented | EI10, EI19 |
| Stage | 9 Deploy | `trustd`, `auditd` (target) | not implemented | EI19 |
| Stage | 10 Operate | Policy, identity, audit (target) | not implemented | EI09, EI14, EI19 |
| Stage | 11 Update and recovery | Trust epoch and keys (target) | not implemented | EI10 |
| Stage | 12 Feedback and change | Not named in owning repositories | partial | [SECURITY.md](../../SECURITY.md), [docs/cvd-intake.md](../cvd-intake.md), CRA runbooks; gap 4 |
| Contract | EC11 Model bundle and task | Co-authority (signature policy) | not implemented | EI09 |
| Contract | EC14 Agent and context | Consumer | not implemented | EI09, EI14; `current_schema_ref` "none" |
| Contract | EC10 Observation / request / result | Through gateway units | not implemented | EI19 |
| Contract | EC17 Status/error | Producer | not implemented | EI19, OD-4 |
| Contract | EC18 Time/counter | Through gateway units (epoch) | not implemented | EI19 |
| Contract | EC09 Programming and installation | EI10 contract reference (maintenance authorization) | not implemented | EI10 |
| Contract | EC06 Test receipt | Producer for its own CI | not implemented | CI emits a job log only ([.github/workflows/ci.yml](../../.github/workflows/ci.yml)); EI28 |
| Contract | (none) Z1 authorization decision, audit record, enrolment record | Producer | not implemented; no row | Gap 1 |

## Organisation ADRs to ratify or reference

| ADR | Relation | Ratification status in this repository |
| --- | --- | --- |
| [ADR-207](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md) runtime domains, trust zones and local control authority | **R** (policy). Consequence for eSec: policy owner; move criteria for eSec issue 5; `trustd` and `auditd` design on the eos ADR-012 provider | Not ratified. `decisions/RATIFY-ADR-207.md` does not exist at this commit; the repository has no `decisions/` directory |
| [ADR-205](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-205-separate-draft-evidence-generation-signing-and-field-authority.md) separate drafting, evidence, generation, signing, manufacturing and field authority | Cited. eSec is not a listed ratifier; OD-11 option B would add it | No record required until OD-11 is decided |
| [ADR-208](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-208-typed-evidence-per-target-operation-and-artifact.md) typed evidence per target, operation and artifact | Cited for evidence and not-run rules | No record required by the adoption map |

## Contracts produced and consumed

From the [contract index](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/contracts/contract-index.csv). eSec has no runtime code, so it produces and consumes no contract today; the roles below are target roles.

| Contract | eSec role (target) | Current state |
| --- | --- | --- |
| EC11 Model bundle and task | Co-authority with eAI and eLLM ("eAI/eLLM + eSec"); signature verified on load | No eSec artifact |
| EC14 Agent and context | Consumer (with gateway units); approval bound to arguments | No eSec artifact; `current_schema_ref` is "none" |
| EC10 Observation / request / result | Through gateway units (`eos-trustd`, `eos-auditd`) | No eSec artifact |
| EC17 Status/error | Producer, as every runtime component is | No eSec artifact |
| EC18 Time/counter | Through gateway units; trust epoch semantics | No eSec artifact |
| EC09 Programming and installation | Contract reference of EI10 (maintenance and factory authority) | No eSec artifact |
| Missing row | Z1 authorization request and scoped decision (flow F06, flow F07), audit append record (flow F17), enrolment record (flow F27) | The index has no row (gap 1) |

## Backlog items owned, with their GitHub issues

| Item | Title | GitHub issue |
| --- | --- | --- |
| EI03 | Hardware rights and generation-scope admission (co-owner) | [ePhysicalAI-PCB-Hardware-Designs#150](https://github.com/embeddedos-org/ePhysicalAI-PCB-Hardware-Designs/issues/150) |
| EI09 | Authenticated runtime events, model admission, context | [eSec#21](https://github.com/embeddedos-org/eSec/issues/21) |
| EI10 | Separated build/maintenance/factory/runtime authorities | [eSec#22](https://github.com/embeddedos-org/eSec/issues/22) |
| EI14 | Optional agent/site/enterprise profile containment (co-owner) | [eFlow#30](https://github.com/embeddedos-org/eFlow/issues/30) |
| EI17 | Architecture doc set wave 1 (co-owner) | [ebuild#571](https://github.com/embeddedos-org/ebuild/issues/571) |
| EI19 | Gateway base units (co-owner) | [eos#629](https://github.com/embeddedos-org/eos/issues/629) |
| EI32 | Application package lifecycle (co-owner) | [eApps#104](https://github.com/embeddedos-org/eApps/issues/104) |

Related, not owned: EI15 G0 security track via private advisories ([.github#56](https://github.com/embeddedos-org/.github/issues/56)); EI21 component boundary migrations, which moves eOffice identity to eSec ([eOffice#140](https://github.com/embeddedos-org/eOffice/issues/140)); EI28 typed results and not-run reporting ([.github#61](https://github.com/embeddedos-org/.github/issues/61)).

## Repository-local ADRs and design documents

The repository has no ADR directory at this commit. The cryptographic provider decision that governs the code eSec would own is eos ADR-012 (status Proposed, in `embeddedos-org/eos` `docs/adr/`). Every design or process document in the repository is reconciled below.

| Document | What it decides or describes | Reconciliation with this set and the org design |
| --- | --- | --- |
| [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) | Evaluates Mbed TLS through the PSA Crypto API as the provider for eos ADR-012 and eSec#5 milestone 1; four swap criteria (footprint, PSA alignment, SBOM, conformance vectors) | **Agrees.** Matches register C10 ("use vetted provider") and EI19 ("build on the eos ADR-012 provider"); it keeps ADR-012 at Proposed, as the org design does |
| [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) | Nine written controls for MCP surfaces (allowlisted servers, pinned versions, credential isolation, redaction, no implicit trust, command allowlists, pinned issuer, no authentication fallback, connection-scoped tasks) | **Agrees.** Consistent with ADR-207 decision 2 (agents propose only), EI14 Z3 admission and the flow F13 constraints; it is written policy with no enforcement in this repository |
| [docs/cvd-intake.md](../cvd-intake.md) | Report template for a private advisory | **Agrees** with EI15 (no public finding details) and with [SECURITY.md](../../SECURITY.md) |
| [docs/cra-reporting.md](../cra-reporting.md) | CRA triggers (CISA KEV as standing trigger), channel, filer role, `security.txt` template, worked timeline | **Agrees** with stage 12 "private security reports"; not placed in the design (gap 4); inconsistencies (gap 6) |
| [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) | CRA deadlines, classification, disclosure fields, seven-step runbook, standing readiness | **Agrees** with EI15; not placed in the design (gap 4); inconsistencies with the two documents above (gap 6) |
| [SECURITY.md](../../SECURITY.md) | Organisation CVD policy | **Agrees**; its SBOM sentence is already tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| [README.md](../../README.md), "Where it fits in EoS" | Places eSec as a "services-tier component (Assurance domain)" | **Conflict** with `architecture.md` §1.2 (L4 Trust) and §5.3 (Z1); tracked in [eSec#23](https://github.com/embeddedos-org/eSec/issues/23) |
| [docs/wiki/](../wiki/Home.md) | Snapshot of commit `7eecc2a` | **Superseded** by the source tree and this set; stale statements tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| [llms.txt](../../llms.txt) | Repository summary for tools | **Conflict** on eos ADR-012 status; tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| [AGENTS.md](../../AGENTS.md) | Agent notes | **Conflict**: says there are no tests; [ci/test_check_docs.py](../../ci/test_check_docs.py) holds 13 (gap 5) |

## Organisation design

- Package: [docs/ecosystem](https://github.com/embeddedos-org/.github/tree/master/docs/ecosystem)
- End-to-end flow: [end-to-end-flow.md](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md)
- Adoption issue: [eSec#23](https://github.com/embeddedos-org/eSec/issues/23)
- Backlog issues: [EI03](https://github.com/embeddedos-org/ePhysicalAI-PCB-Hardware-Designs/issues/150), [EI09](https://github.com/embeddedos-org/eSec/issues/21), [EI10](https://github.com/embeddedos-org/eSec/issues/22), [EI14](https://github.com/embeddedos-org/eFlow/issues/30), [EI17](https://github.com/embeddedos-org/ebuild/issues/571), [EI19](https://github.com/embeddedos-org/eos/issues/629), [EI32](https://github.com/embeddedos-org/eApps/issues/104)

## How to keep the set current

1. When a change touches policy, CI, the docs check or a security document, update the affected file and its "Last verified against" line.
2. When security code lands in this repository (eSec issue 5), move from the short variant to the full set (EI17) and replace "not implemented" rows in the traceability table with paths.
3. Run `python3 ci/check_docs.py` and `python3 -m unittest discover -s ci`; the first scans every Markdown file under `docs/`, including this directory, for one H1 per file and resolvable relative links.
4. When a source document changes, update [llms-full.txt](../../llms-full.txt) in the same commit (its own header asks for this); at a7e75ed its five sections are byte-identical to their sources (checked 2026-12-16).
5. Never add security finding details to these files (EI15).

## Gap tracking

The gaps from the first pass that no existing backlog item covered are tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25). Organisation-level gaps found in the same pass became backlog items EI27 to EI35 in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml). Gaps found in the second pass (2026-12-16, design-flow traceability) are in the "Second pass" section of [eSec#25](https://github.com/embeddedos-org/eSec/issues/25); those whose fix belongs in the organisation design are tracked there by EI36 to EI40 in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml) or by open decisions OD-13 to OD-16 ([open decisions](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/open-decisions.md)).

## Gaps

| # | Gap | Evidence | Tracked by |
| --- | --- | --- | --- |
| 1 | The contract index has no row for the Z1 authorization request and scoped decision (flow F06, flow F07; diagram 06 edge POL to WF "scoped decision"), the audit append record (flow F17) or the identity-enrolment record (flow F27); the Trust cluster output "decision/key-use handle" has no contract | `contracts/contract-index.csv` EC01 to EC19; EC14 covers agent manifests and context, EC10 runtime envelopes; EI29 lists only "application identity (eSec)" | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| 2 | Twenty eSec-owned register entries have no backlog item and no deployable unit: A05, B07, C01, C03, C04, C05, C06, D03, D10, E06, S2-04, S2-06 (redaction), S2-07, S2-13, S2-32, S2-33, S2-34, S2-39, AO08, V1003 | Register owners; `architecture.md` §5.1 gives eSec `eos-trustd` and `eos-auditd` (and `eos-mcpd` jointly with eFlow), none of which covers these entries; no backlog item cites these IDs or their subjects | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| 3 | ADR-207 ratification record and ADR directory are absent | No `decisions/` directory; ADR-207 ratification table names `decisions/RATIFY-ADR-207.md` for eSec | EI17 ([ebuild#571](https://github.com/embeddedos-org/ebuild/issues/571)), [eSec#23](https://github.com/embeddedos-org/eSec/issues/23) |
| 4 | The org-wide CVD intake and CRA reporting process that eSec runs has no home in the design: register C09 names ".github/ebuild; security maintainers", stage 12 owning repositories omit eSec, diagram 07 draws "Triage + issue" with no private path, and no catalog cluster names it | [SECURITY.md](../../SECURITY.md) "Scope"; [docs/cra-reporting.md](../cra-reporting.md); end-to-end flow stage 12; `diagrams/07-update-feedback.mmd`; EI15 covers Phase 1 findings only | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| 5 | AGENTS.md says "there are no tests"; the docs check has 13 unit tests | [AGENTS.md](../../AGENTS.md), "Build / test / lint"; [ci/test_check_docs.py](../../ci/test_check_docs.py) | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) (related EI16) |
| 6 | The two CRA documents and the intake template disagree (final-report clock, `Expires` format, triage-note fields) | See [EXECUTION-FLOW.md](EXECUTION-FLOW.md#gaps) | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| 7 | The adoption-map eSec row lists EI03, EI09, EI10, EI14, EI17 and EI19 but omits EI32, whose `owner_repo` includes eSec | adoption map eSec row; backlog EI32; [eSec#23](https://github.com/embeddedos-org/eSec/issues/23) lists EI32 | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| 8 | No CODEOWNERS file, and the adoption-map owner role is not recorded in the repository | No `CODEOWNERS` at the root, in `.github/` or in `docs/`; `architecture.md` §2 "Owners" | EI01 (OD-7) |
| 9 | README places eSec as a "services-tier component (Assurance domain)"; v10.2.1 places it at L4 Trust, zone Z1 | [README.md](../../README.md) "Where it fits in EoS"; `architecture.md` §1.2 and §5.3 | [eSec#23](https://github.com/embeddedos-org/eSec/issues/23) |

# eSec: component design

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Component table

Owners: named owners and backups are open decision OD-7; the repository has no CODEOWNERS file. "eSec maintainers" below means the role, not named people.

| Component | Path | Responsibility | Owner |
| --- | --- | --- | --- |
| CVD policy | [SECURITY.md](../../SECURITY.md) | Organisation-wide disclosure policy: private advisory channel, response targets, scope, safe harbour | eSec maintainers |
| Security contact | [.well-known/security.txt](../../.well-known/security.txt) | RFC 9116 `Contact`, `Expires`, `Policy` fields | eSec maintainers |
| Intake template | [docs/cvd-intake.md](../cvd-intake.md) | Template for a private security advisory | eSec maintainers |
| CRA runbooks | [docs/cra-reporting.md](../cra-reporting.md), [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) | Reporting triggers, channel, clock and step-by-step workflow (operational, not legal advice) | eSec maintainers |
| Provider evaluation | [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) | Evaluation of Mbed TLS for eos ADR-012 (Proposed) and issue 5 milestone 1 | eSec maintainers |
| MCP hardening notes | [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) | Policy notes for Model Context Protocol surfaces | eSec maintainers |
| Wiki mirror | [docs/wiki/Home.md](../wiki/Home.md) and siblings | Offline copy of the wiki pages | eSec maintainers |
| Docs check | [ci/check_docs.py](../../ci/check_docs.py) | One H1 per doc, relative links resolve, `security.txt` fields and expiry | eSec maintainers |
| Docs-check tests | [ci/test_check_docs.py](../../ci/test_check_docs.py) | 13 `unittest` cases for fences, headings, `Expires` format and root-relative links | eSec maintainers |
| CI and policy workflows | [.github/workflows/ci.yml](../../.github/workflows/ci.yml), [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml), [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md) | Run the docs check; call the organisation linked-issue policy | eSec maintainers |
| Machine-readable index | [llms.txt](../../llms.txt), [llms-full.txt](../../llms-full.txt) | Doc index and concatenated docs | eSec maintainers |

## Public interfaces

- The CVD intake path: the private advisory URL in [.well-known/security.txt](../../.well-known/security.txt) and [SECURITY.md](../../SECURITY.md). Other repositories point to it.
- The docs-check command `python3 ci/check_docs.py` (exit code 0 or 1), used by [.github/workflows/ci.yml](../../.github/workflows/ci.yml).
- No code API. The planned C API surface (`eos/crypto.h`, `eos/security.h`) lives in eos ([mbedtls-evaluation.md](../mbedtls-evaluation.md), section 4).

## Component diagram

```mermaid
flowchart TB
  subgraph POLICY["Policy and documents"]
    SEC["SECURITY.md"]
    TXT[".well-known/security.txt"]
    DOCS["docs/*.md and docs/wiki/*.md"]
    LLMS["llms.txt, llms-full.txt"]
  end
  subgraph CHECK["Verification"]
    CHK["ci/check_docs.py"]
    TST["ci/test_check_docs.py"]
  end
  subgraph WF["Workflows"]
    CI[".github/workflows/ci.yml"]
    LI[".github/workflows/linked-issue.yml"]
  end
  CI --> CHK
  CHK --> TXT
  CHK --> DOCS
  TST --> CHK
  SEC --> TXT
```

Target components (v10.2.1, not implemented):

```mermaid
flowchart LR
  WF2["Durable workflow Z2 (owner: OD-9)"] -->|"request with arguments"| TRUSTD["eos-trustd: identity and policy (Z1, target)"]
  TRUSTD -->|"scoped decision"| WF2
  TRUSTD --> AUDITD["eos-auditd: append-only audit (Z1, target)"]
  TRUSTD --> PROV["eos ADR-012 crypto provider (Proposed)"]
```

## Extension points

- New security documents under `docs/` are picked up by the docs check automatically ([ci/check_docs.py](../../ci/check_docs.py), `doc_files()`).
- Target: Z1 units are listed in `gateway.units[]` of the EC01 profile with name, owner, zone, dependencies, readiness and restart (EI19).

## Current state

The repository has documentation components and one verification script; no runtime component exists ([AGENTS.md](../../AGENTS.md)). The README lists the planned scope (crypto abstraction, key management, device identity, secure storage, capabilities and permissions, attestation, certificates and TLS, TPM, secure element and HSM adapters, TrustZone adapters) and states that none of it is implemented here ([README.md](../../README.md), "What eSec is meant to own").

## Target state (v10.2.1)

| Unit or role | Zone | Design source | Backlog |
| --- | --- | --- | --- |
| `eos-trustd` identity and policy | Z1 | `architecture.md` §5.1 gateway unit table; ADR-207 decision 5 | EI19 |
| `eos-auditd` audit | Z1 | `architecture.md` §5.1 gateway unit table | EI19 |
| `eos-mcpd` (optional, shared with eFlow) | Z3 boundary | `architecture.md` §5.1 gateway unit table | EI14 |
| Identity enrolment authority (`trustd`) | Z1 | end-to-end flow, authority table | EI10, EI19 |
| Policy owner for ADR-207 | Z1 | ADR-207 ratification table | EI17 (record) |

These rows are design requirements only. A first design record per unit (EI19) is still to be written.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No first design record for `eos-trustd` or `eos-auditd` | No source or design file for either unit in this repository; EI19 acceptance criteria | EI19 ([eos#629](https://github.com/embeddedos-org/eos/issues/629)) |
| eSec is a co-owner of EI03 but no acceptance criterion names an eSec deliverable | EI03 `owner_role` "hardware + eSec + ebuild maintainers"; its three acceptance criteria cover rights labels, receipts and eligibility only | EI03 ([ePhysicalAI-PCB-Hardware-Designs#150](https://github.com/embeddedos-org/ePhysicalAI-PCB-Hardware-Designs/issues/150)) |

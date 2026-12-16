# eSec: dependency graph

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Build and runtime dependencies

There is no build and no runtime ([AGENTS.md](../../AGENTS.md)). No third-party code is vendored or imported; `git ls-files` lists 32 files, none of them third-party. The docs check and its tests use only the Python standard library.

| Dependency | Version or reference | Where pinned | Used by |
| --- | --- | --- | --- |
| Python | `3.13` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml), `setup-python` `python-version` | CI docs check; local runs use any Python 3 ([README.md](../../README.md), "Quick start") |
| `os`, `re`, `sys`, `datetime` (standard library) | Python version | Not pinned separately | [ci/check_docs.py](../../ci/check_docs.py) |
| `tempfile`, `unittest` (standard library) | Python version | Not pinned separately | [ci/test_check_docs.py](../../ci/test_check_docs.py) |
| `actions/checkout` | `v4` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) | Job `docs` |
| `actions/setup-python` | `v5` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) | Job `docs` |
| Runner image | `ubuntu-latest` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) | Job `docs` |
| Organisation linked-issue policy | `embeddedos-org/.github/.github/workflows/linked-issue-policy.yml` at commit `9c70a2440f2cfca5551523fc0a18d7e77bf31ab3`, `policy_ref` the same commit | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) | Job `policy` |

The `.gitignore` entries for C objects and libraries and for Python bytecode and virtual environments ([.gitignore](../../.gitignore)) anticipate builds that do not exist yet.

## Organisation repositories consumed and consuming

| Direction | Repository | What | Evidence |
| --- | --- | --- | --- |
| Consumed | `.github` | Reusable linked-issue policy workflow (pinned SHA); organisation design package | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Consumed (reference) | `eos` | Current home of crypto and security code; eos ADR-012 (Proposed); CTest targets listed in the README | [README.md](../../README.md) "Status" and "Quick start"; [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) |
| Consumed (reference) | `embeddedos-stack` | KEV gate (`docs/kev-gate.md`) as the CRA trigger record; component manifest spec `schemas/component-v1.md` for consumers | [docs/cra-reporting.md](../cra-reporting.md), "The trigger"; [README.md](../../README.md), "Where it fits in EoS" |
| Consumed (reference) | `EoSim` | Agent-fabric gateway evaluation `docs/mcp-gateway-eval.md` that adopts the MCP controls | [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) |
| Consumed (reference) | `ebuild` | `ebuild sbom` as the fastest affected-version lookup | [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) §5 |
| Consuming today | Every embeddedos-org repository | CVD policy and the eSec advisory intake channel | [SECURITY.md](../../SECURITY.md), "Scope" |
| Consuming (target) | Gateway units (`eos-apid`, workflow owner per OD-9) | flow F06, flow F07 decisions | flow matrix; EI19 |
| Consuming (target) | eDB, eOffice | Identity and authorization delegated to eSec | ADR-207 decision 8; EI09, EI21 |
| Consuming (target) | eFlow, eVera, eSyncBridge-Agents | EC14 approval decisions | contract index |
| Consuming (target) | eAI, eLLM | EC11 model signature policy | contract index |
| Consuming (target) | eBoot, eFirmware | Trust epoch and keys (stage 11, flow F19) | end-to-end flow, stage 11 |
| Consuming (target) | ePhysicalAI-PCB-Hardware-Designs | Enrolment at manufacturing (flow F27; register C11, HW17, L10) | capability register; `baseline/hardware-engineering-reference.md` |
| Consuming (target) | eIPC | Possible move of broker, registry, health, policy or audit services to eSec or eDB | EI21 acceptance criteria |
| Consuming (target) | eApps, eOffice, eBrowser | Application package lifecycle and permission enforcement (co-owner) | EI32 |

Per the README, consumers should depend on eSec through a component manifest in the composition layer, not by pointing at this repository directly ([README.md](../../README.md), "Where it fits in EoS"). In `diagrams/02-ownership-and-dependencies.mmd` eSec sits in node RT, which depends on the contract index (SPEC) and feeds ebuild (BUILD); eSec has no artefact on that edge today.

## Dependency diagram

```mermaid
graph LR
  GHREPO[".github: linked-issue policy at 9c70a24"] --> ESEC["eSec"]
  PY["Python 3.13 standard library"] --> ESEC
  ACT["actions/checkout v4, actions/setup-python v5"] --> ESEC
  EOS["eos: code home, ADR-012 Proposed"] -.->|"reference"| ESEC
  STACK["embeddedos-stack: KEV gate, component manifest"] -.->|"reference"| ESEC
  ESEC -->|"CVD policy and intake"| ALL["all embeddedos-org repositories"]
  ESEC -.->|"target: flow F06, F07"| GW["gateway units"]
  ESEC -.->|"target: identity"| EDB["eDB, eOffice"]
  ESEC -.->|"target: EC14 decisions"| EFLOW["eFlow, eVera"]
  ESEC -.->|"target: EC11 policy"| EAI["eAI, eLLM"]
  ESEC -.->|"target: trust epoch and keys"| BOOT["eBoot, eFirmware"]
  ESEC -.->|"target: enrolment"| HWR["ePhysicalAI-PCB-Hardware-Designs"]
```

Dashed edges are target or reference only.

## Licence notes

- The repository is MIT licensed ([LICENSE](../../LICENSE); [README.md](../../README.md), "License").
- The proposed provider, Mbed TLS, is Apache-2.0 according to [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) §4; it would be imported in eos, not here, with a `NOTICE` entry and an SBOM entry (§4 criterion 3, §6 change 5).

## Current state

No third-party code is vendored or imported. The external references are two GitHub Actions, the runner image, the Python version and the organisation reusable workflow listed above.

## Target state (v10.2.1)

- When code lands, every dependency is pinned in one lock and listed in a per-build SBOM produced through the organisation reusable SBOM workflow in `release.yml` (end-to-end flow, stage 7; ADR-205).
- Z1 units build on the eos ADR-012 provider (EI19), with the provider version pinned and its advisories wired into the intake ([docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) §4).
- Consumers pin eSec through the composer (ADR-203; embeddedos-stack).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Z1 units are designed to build on eos ADR-012, which is still Proposed | EI19 acceptance; [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) §4 | [eSec#5](https://github.com/embeddedos-org/eSec/issues/5) (milestone 1) |
| SECURITY.md lists per-build CycloneDX SBOMs "emitted by CI (see `.github/workflows/`)"; no workflow in this repository emits one | [SECURITY.md](../../SECURITY.md), "EU Cyber Resilience Act readiness"; [.github/workflows/ci.yml](../../.github/workflows/ci.yml) runs only the docs check | [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| `llms.txt` says eos ADR-012 "selects Mbed TLS"; the README and the evaluation say ADR-012 is Proposed | [llms.txt](../../llms.txt); [README.md](../../README.md), "Status" | [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |

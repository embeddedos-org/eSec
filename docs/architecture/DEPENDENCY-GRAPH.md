# eSec: dependency graph

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Build and runtime dependencies

There is no build and no runtime ([AGENTS.md](../../AGENTS.md)). The docs check uses only the Python standard library ([ci/check_docs.py](../../ci/check_docs.py) imports `os`, `re`, `sys` and `datetime`).

| Dependency | Version or reference | Where pinned |
| --- | --- | --- |
| Python | `3.13` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml), `setup-python` input |
| `actions/checkout` | `v4` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| `actions/setup-python` | `v5` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| Runner image | `ubuntu-latest` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| Organisation linked-issue policy | `embeddedos-org/.github/.github/workflows/linked-issue-policy.yml` at commit `9c70a2440f2cfca5551523fc0a18d7e77bf31ab3` | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) |

## Organisation repositories consumed and consuming

| Direction | Repository | What | Evidence |
| --- | --- | --- | --- |
| Consumed | `.github` | Reusable linked-issue policy workflow; organisation design package | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Consumed (reference) | `eos` | Current home of crypto and security code; eos ADR-012 (Proposed) | [README.md](../../README.md), [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) |
| Consuming today | Every embeddedos-org repository | CVD policy and intake channel | [SECURITY.md](../../SECURITY.md), "Scope" |
| Consuming (target) | eDB, eOffice | Identity and authorization delegated to eSec | ADR-207 decision 8; EI09, EI21 |
| Consuming (target) | eFlow, eVera, gateway units | EC14 approval decisions | contract index |
| Consuming (target) | eAI, eLLM | EC11 model signature policy | contract index |
| Consuming (target) | eBoot, eFirmware | Trust epoch and keys (stage 11) | end-to-end flow, stage 11 |
| Consuming (target) | eIPC | Possible move of broker, registry, health, policy or audit services to eSec or eDB | EI21 acceptance criteria |

Per the README, consumers should depend on eSec through a component manifest in the composition layer (`schemas/component-v1.md` in embeddedos-stack), not by pointing at this repository directly ([README.md](../../README.md), "Where it fits in EoS").

## Dependency diagram

```mermaid
graph LR
  GHREPO[".github (linked-issue policy, pinned SHA)"] --> ESEC["eSec"]
  EOS["eos (code home, ADR-012 Proposed)"] -.->|"reference"| ESEC
  ESEC -->|"CVD policy"| ALL["all embeddedos-org repositories"]
  ESEC -.->|"target: identity"| EDB["eDB"]
  ESEC -.->|"target: identity"| EOFF["eOffice"]
  ESEC -.->|"target: EC14 decisions"| EFLOW["eFlow, eVera"]
  ESEC -.->|"target: EC11 policy"| EAI["eAI, eLLM"]
  ESEC -.->|"target: trust epoch and keys"| BOOT["eBoot, eFirmware"]
```

Dashed edges are target or reference only.

## Licence notes

- The repository is MIT licensed ([LICENSE](../../LICENSE)).
- The proposed provider, Mbed TLS, is Apache-2.0 according to [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) section 4; it would be imported in eos, not here.

## Current state

No third-party code is vendored or imported. The only external references are the GitHub Actions and the organisation reusable workflow listed above.

## Target state (v10.2.1)

- When code lands, every dependency is pinned in one lock and listed in a per-build SBOM produced through the organisation reusable SBOM workflow in `release.yml` (end-to-end flow, stage 7; ADR-205).
- Z1 units build on the eos ADR-012 provider (EI19).
- Consumers pin eSec through the composer (ADR-203; embeddedos-stack).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Z1 units are designed to build on eos ADR-012, which is still Proposed | EI19 acceptance; eos `docs/adr/ADR-012-cryptographic-provider-selection.md` status "Proposed"; [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) section 4 | [eSec#5](https://github.com/embeddedos-org/eSec/issues/5) (milestone 1) |
| SECURITY.md lists per-build CycloneDX SBOMs "emitted by CI (see `.github/workflows/`)"; no workflow in this repository emits one and the text does not name the producing repository: not verified | [SECURITY.md](../../SECURITY.md), "EU Cyber Resilience Act readiness"; [.github/workflows/ci.yml](../../.github/workflows/ci.yml) runs only the docs check | [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |
| `llms.txt` says eos ADR-012 "selects Mbed TLS" and that eos AES and SHA pass NIST vectors; the README and the evaluation say ADR-012 is Proposed, and the vector claim cannot be verified from this repository | [llms.txt](../../llms.txt); [README.md](../../README.md), "Status"; [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) | [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) |

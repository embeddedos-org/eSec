# eSec: system overview

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Purpose and scope

eSec is the security framework of EmbeddedOS (EoS): security services above the boot chain and the home of the organisation's security policy ([README.md](../../README.md)). In the v10.2.1 design it is the L4 Trust layer and the owner of trust zone Z1: policy, identity, keys, authorization, audit and receiver enforcement (`architecture.md` §1.2 and §5.3, ADR-207).

Today the repository's scope is policy and documentation:

- the coordinated vulnerability disclosure (CVD) policy for every embeddedos-org repository ([SECURITY.md](../../SECURITY.md));
- the RFC 9116 contact file ([.well-known/security.txt](../../.well-known/security.txt));
- security documents: [cvd-intake.md](../cvd-intake.md), [cra-reporting.md](../cra-reporting.md), [cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md), [mbedtls-evaluation.md](../mbedtls-evaluation.md), [mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md);
- a docs check and its unit tests ([ci/check_docs.py](../../ci/check_docs.py), [ci/test_check_docs.py](../../ci/test_check_docs.py)).

## Out of scope

- Verified boot. It belongs to eBoot ([README.md](../../README.md), "Where it fits in EoS").
- Security code today. Crypto and security code live in `embeddedos-org/eos` (`services/crypto/`, `services/security/`, package verification in `services/pkg/eos_pkg.c`). These paths exist on eos master at 72237db (checked read-only through the GitHub API on 2026-12-15). This repository is deliberately not a mirror of them ([README.md](../../README.md)).
- Legal advice. The CRA documents are operational runbooks ([cra-reporting.md](../cra-reporting.md), "What this page is not").

## Context diagram

```mermaid
flowchart LR
  REP["Reporter (outside the organisation)"] -->|"private advisory"| ESEC["eSec repository: policy, CVD, docs"]
  ESEC -->|"CVD policy for all repositories"| ORG["embeddedos-org repositories"]
  EOS["eos: services/crypto, services/security (current code home)"] -.->|"move proposed in eSec#5"| ESEC
  GH[".github: linked-issue policy workflow, design package"] --> ESEC
  ESEC -.->|"target: Z1 policy, identity, audit"| GW["Gateway units (target)"]
  ESEC -.->|"target: signing and enrolment policy"| REL["Release and factory authorities (target)"]
```

Solid edges exist today; dashed edges are target or proposed.

## Deployment or build targets

None. There is no build manifest and no source code ([AGENTS.md](../../AGENTS.md), "Build / test / lint"). The only executable artefacts are Python 3 standard-library scripts run by CI ([.github/workflows/ci.yml](../../.github/workflows/ci.yml)).

## Current state

- Policy and documentation only; the README states "This repository holds no security code yet (Planned)" ([README.md](../../README.md), "Status").
- Status of the eos-side code (Experimental, RSA and ECC stubs) is reported in [README.md](../../README.md) from eos's own maturity table; this set does not re-verify those statements.
- The proposed provider replacement (Mbed TLS through PSA Crypto, eos ADR-012, status Proposed) is evaluated in [mbedtls-evaluation.md](../mbedtls-evaluation.md).
- Whether code moves here is open in [eSec#5](https://github.com/embeddedos-org/eSec/issues/5).
- No implementation of zone Z1 exists anywhere in the organisation (`architecture.md` §5.3; ADR-207 context).

## Target state (v10.2.1)

- eSec owns L4 Trust and zone Z1; implementation stays in eos until eSec move criteria are met (ADR-207 decision 3).
- Z1 base units `eos-trustd` (identity and policy) and `eos-auditd` (audit), each with an owner, backup, zone and first design record, built on the eos ADR-012 provider; every "eSec approval" path is gated on `eos-trustd` (EI19).
- Identity is delegated to eSec; no repository-local identity authority in EoS profiles (ADR-207 decision 8, EI21).
- eSec is target owner of release signing policy (stage 7), identity enrolment policy (stage 8) and trust epoch and keys (stage 11) (end-to-end flow).
- Authenticated runtime events and model admission (EI09), separated authorities (EI10), agent containment (EI14).
- The full eight-file set replaces this short variant when code lands (EI17).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Move criteria for eSec issue 5 are not recorded, and the proposal text the issue cites is not in the repository | ADR-207 ratification table (eSec consequence: "move criteria for eSec issue 5"); issue #5 body cites `docs/merge-proposal.md`, which does not exist at this commit; the README still calls the move "an open proposal" | [eSec#5](https://github.com/embeddedos-org/eSec/issues/5) |
| Zone Z1 has no implementation and no first design record | No source code in the repository ([AGENTS.md](../../AGENTS.md)); EI19 acceptance: "Each unit has a first design record in the owning repository's docs/architecture" | EI19 ([eos#629](https://github.com/embeddedos-org/eos/issues/629)) |

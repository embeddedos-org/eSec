# System overview

## Scope

eSec is meant to be the security-services component of EmbeddedOS (EoS): crypto
abstraction, key management, device identity, secure storage, capabilities,
attestation and TLS integration, above the boot chain. Verified boot belongs to
eBoot, not here.

## Status

Planned. This repository has no security code and no build. Its contents are the
organization security policy, security documentation and a docs check. The
planned code is in `embeddedos-org/eos`, and whether it moves here is open
([issue #5](https://github.com/embeddedos-org/eSec/issues/5)). Issue #5 says no
code moves until a maintainer approves each of its three milestones.

## Position in EoS

- Domain: Assurance (ADR-207 zone Z1, trust and audit).
- Depends on: `eos` (platform code, today's home of the security code).
- Consumed by: other components through a component manifest in the composition
  layer, not by pointing at this repository.

## Decisions that govern this

- ADR-207 (Proposed): eSec is the policy owner for Z1. Implementation stays in
  `eos` until eSec's move criteria are met.
- ADR-207 identity clause (EI21): identity is delegated to eSec; no repository
  keeps its own identity authority in an EoS profile.

```mermaid
flowchart TB
  subgraph Z1["Z1 trust and audit"]
    eSec["eSec: policy, identity (planned)"]
  end
  eos["eos: crypto and security code today"] --> eSec
  eBoot["eBoot: verified boot"] -.-> eos
```

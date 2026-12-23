# eSec architecture

This directory holds the architecture documents for eSec. It is the **short
variant** from the EoS v10.2.1 adoption edition: eSec has no code on `master`,
so each file states its scope, status and governing decisions, and nothing
more. The full set is due when security code lands in this repository
(backlog item EI17).

## Status

| Field | Value |
| --- | --- |
| Role | Security policy and planned security services (Assurance domain, Z1 trust and audit) |
| Implementation | Lives in [`embeddedos-org/eos`](https://github.com/embeddedos-org/eos) under `services/crypto/` and `services/security/` |
| Maturity (Phase 1 audit, 2026-12-15) | Experimental |
| Build and tests here | No build. CI runs `python3 ci/check_docs.py` and its unit tests |

## Files

| File | Scope |
| --- | --- |
| [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | What eSec is and where it sits in EoS |
| [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) | Planned components and where their code lives today |
| [DATA-FLOW.md](DATA-FLOW.md) | Which data eSec would hold and which it would not |
| [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Dependencies on other repositories |
| [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | How the one check in this repository runs |
| [ERROR-HANDLING.md](ERROR-HANDLING.md) | Fail-closed behaviour of the security code in `eos` |
| [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Trust boundaries and the rules that govern them |

## Governing decisions

- [ADR-207](https://github.com/embeddedos-org/.github/blob/docs/ecosystem-v10-2-1/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md):
  keeps the seven trust zones and local control authority. Status: Proposed. eSec's
  ratification record is pending, see [decisions/RATIFY-ADR-207.md](../../decisions/RATIFY-ADR-207.md).
- [ADR-205](https://github.com/embeddedos-org/.github/blob/docs/ecosystem-v10-2-1/decisions/ADR-205-separate-draft-evidence-generation-signing-and-field-authority.md):
  separates drafting, evidence, signing and field authority. Status: Proposed.
- eos ADR-012 (cryptographic provider): Proposed, not accepted.

## Backlog items this repository owns

- EI09, authenticated runtime events, model admission, context (primary)
- EI10, separated build, maintenance, factory and runtime authorities (primary)
- EI03, EI14, EI17, EI19, EI21 (co-owner or dependent; see the adoption map)

Backlog items are tracked as issues in this repository: [#21](https://github.com/embeddedos-org/eSec/issues/21),
[#22](https://github.com/embeddedos-org/eSec/issues/22).

## Diagram

```mermaid
flowchart LR
  eSec["eSec (policy, Z1 design)"] -->|move criteria, issue 5| eos["eos services/crypto, services/security"]
  eSec -. "policy and docs" .-> SECURITY["SECURITY.md, security.txt"]
```

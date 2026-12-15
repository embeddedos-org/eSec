# Dependency graph

## Scope

The repositories this one depends on or is tied to. Source: the adoption map and
ADR-207 in `embeddedos-org/.github` (branch `docs/ecosystem-v10-2-1`).

## Dependencies

| Repository | Relation | Source |
| --- | --- | --- |
| `eos` | Holds the crypto and security code; the platform eSec is meant to sit on | README, adoption map |
| `eBoot` | Verified boot; eSec does not own it | README |
| `.github` | Holds the ADRs and the ecosystem register | ADR register |
| `eDB` | Host storage; identity delegated to eSec | adoption map (eDB row) |
| `eOffice` | Identity delegated to eSec | adoption map (eOffice row) |

## Graph

```mermaid
flowchart TB
  eSec --> eos
  eSec -. "boot is out of scope" .-> eBoot
  eDB -. "identity from" .-> eSec
  eOffice -. "identity from" .-> eSec
```

# Security architecture

## Scope

The trust boundaries and rules that the planned eSec services must keep. Nothing
here is an isolation claim: ADR-207 says names, containers and process boundaries
alone are not isolation evidence.

## Trust rules (from ADR-207)

1. The device controller owns its outputs. AI, MCP tools, workflows, MQTT messages,
   model updates, cloud services and debuggers have no direct route to an actuator.
2. A component enters a profile only when its open private P0 or P1 security
   findings are fixed or owner-accepted (EI15).
3. Isolation claims need MPU, MMU, IOMMU, ACL or equivalent enforcement, with tests.

## Reporting

Do not report suspected vulnerabilities in public issues. Follow
[SECURITY.md](../../SECURITY.md) or [cvd-intake.md](../cvd-intake.md).

## Trust boundaries

```mermaid
flowchart LR
  subgraph Z0["Z0 controller"]
    ctrl["Deterministic controller"]
  end
  subgraph Z1["Z1 trust and audit"]
    eSec["eSec policy (planned)"]
  end
  subgraph Z3["Z3 inference and third-party code"]
    ai["AI and agents"]
  end
  ai -- "request only" --> eSec
  eSec -- "allowed request" --> ctrl
  ai -. "no direct path (blocked)" .-> ctrl
```

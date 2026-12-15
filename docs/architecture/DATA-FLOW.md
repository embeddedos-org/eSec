# Data flow

## Scope

What security data eSec would hold, and what it would not, under ADR-207 and
ADR-108. Nothing here flows in code yet.

## Rules that apply

- Identity and authorization are delegated to eSec (ADR-207 clause 8). Other
  repositories such as eDB and eOffice keep no identity authority of their own in an EoS
  profile.
- Control traffic does not pass through security services as a shortcut. The
  control path is sensor, controller, output limits, actuator (ADR-207 clause 2).
- Trust, policy and audit traffic is kept separate from data and commands
  (ADR-108).

## Planned flows

```mermaid
flowchart LR
  req["Request for an operation"] --> policy["eSec policy decision (planned)"]
  policy --> audit["audit record (auditd, planned)"]
  policy --> ctrl["device controller checks its own limits"]
  ctrl --> act["actuator"]
```

The diagram is the ADR-207 control rule, not an implementation. The device
controller makes the final independent check.

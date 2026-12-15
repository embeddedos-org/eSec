# Error handling

## Scope

How the security code in `eos` is meant to fail. eSec does not yet own that code,
so this file records the current behaviour in `eos` and the rule to keep.

## Rule: fail closed

When a security check cannot run, the operation is refused. It is never
silently accepted.

Observed in `eos` (as stated in this repository's README, not re-verified here):

- RSA and ECC sign and verify refuse to run unless a build defines
  `EOS_ALLOW_STUB_CRYPTO`. That flag is for test builds only.
- Package signature verification refuses to verify with no trust anchor set. Only
  builds that define `EOS_ALLOW_UNSIGNED_PKG` skip it.

ADR-207 clause 4 requires an unbuilt backend to return an error, never a stub
success. It states this for eAI; it is not yet applied to the security code in
`eos`, which still has stub paths (the RSA and ECC stubs above).

```mermaid
flowchart TD
  op["Security operation"] --> ready{"Implementation and trust anchor present?"}
  ready -- no --> refuse["Refuse, return error"]
  ready -- yes --> verify["Verify"]
  verify -- fails --> refuse
  verify -- passes --> ok["Accept"]
```

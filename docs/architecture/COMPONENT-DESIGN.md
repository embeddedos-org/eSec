# Component design

## Scope

The components eSec is planned to own, with the place each one lives today. No
component is implemented in this repository.

## Status per component

| Planned component | Code today (in `eos`) | State in `eos` |
| --- | --- | --- |
| Crypto abstraction | `services/crypto/` | SHA-2, AES Experimental; Ed25519 has tests; RSA and ECC are stubs that refuse to run unless `EOS_ALLOW_STUB_CRYPTO` is set |
| Keystore and ACL | `services/security/` | Experimental |
| Firmware-signature helpers | `services/security/` | No test |
| Package signature verification | `services/pkg/eos_pkg.c` | Experimental; needs a platform trust anchor |
| Key management, device identity, attestation, TLS, TPM/HSM and TrustZone adapters | none | Planned |

The table follows the status words in `eos`'s README section on these areas. It
is not independently verified here.

## Decisions

- Crypto provider: eos ADR-012 proposes Mbed TLS through PSA Crypto. Status:
  Proposed. See [mbedtls-evaluation.md](../mbedtls-evaluation.md).
- Trust and audit units `trustd` and `auditd` (EI19): owners not yet assigned.

```mermaid
flowchart LR
  crypto["crypto abstraction"] --> keys["key management"]
  keys --> identity["device identity"]
  identity --> attest["attestation"]
  crypto -. "provider: ADR-012 (Proposed)" .-> mbed["Mbed TLS / PSA"]
```

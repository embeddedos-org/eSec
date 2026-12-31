# CY1 — DAC provisioning contract for the Matter hub

**Repo:** `embeddedos-org/eSec` ·
**Domain step:** smart-home-iot, 2026-12-03 ·
**Status:** design note (docs-only, no code) ·
**Stage:** building · **Bundle:** 0/5

A hub cannot ship Matter Device Attestation Certificate (DAC)
provisioning without a written contract: who holds the root, who signs
what, and how a DAC is verified at commissioning time and revoked
afterwards. This note is that contract. It scopes the trust chain only
— no key material, no code, no host↔HSM command surface is defined
here.

## 1. Premises (verified live 2026-12-03)

- **CY3 landed.** The eHSM-Pro datasheet is complete:
  `eCAD-Hardware-Products` PR #120, merged 2026-11-30
  (`a0f4cd4d3348f3d0db5b1125c2b11d358cf26970`). The six completion
  rows pin the HSM the root CA lives in: FIPS 140-3 Level 3, NXP
  LS1046A, tamper-evident battery-backed SRAM key storage, NIST
  SP 800-90B true RNG, zeroize < 1 ms on tamper, host API
  `sign / attest / provision / zeroize`.
- **Envelope enforcement landed.** `eos` PR #244; the refusal gate is
  live in `eos/services/pkg/eos_pkg.c:1252–1315`
  (`eos_pkg_enforceable_capabilities()` returns 0 and `eos_pkg_run()`
  refuses any package declaring a capability the loader cannot
  enforce). The DAC contract and the envelope are complementary, not
  the same thing: the DAC attests *which device this is*; the envelope
  enforces *what it may do once running*. A valid DAC never implies a
  capability, and a capability is never granted on attestation alone.
- **Spec target:** CSA Matter 1.6.1 Core Specification (doc 23-27349),
  Ch. 5 (commissioning) and the attestation chapters. Matter 1.7 is
  draft only — see §6.

## 2. Trust model

Three tiers, one root of trust:

```
offline root CA (PAA)            held in eHSM-Pro, never leaves it
  └─ per-fleet intermediate CA   one per fleet (product line + factory run)
       └─ Device Attestation Certificate (DAC)   one per device
```

- **Offline root CA / Product Attestation Authority (PAA).** The
  root key is generated inside eHSM-Pro and never exported — the
  HSM's tamper-evident SRAM and < 1 ms zeroize are the whole reason
  the root lives there and nowhere else. The root signs exactly one
  thing per fleet: the fleet intermediate. It is used offline, on a
  ceremony basis, with dual control; it never signs device CSRs
  directly and never touches a network.
- **Per-fleet intermediate CA.** One intermediate per fleet, so a
  compromised fleet key (or a fleet's end-of-life) revokes one fleet,
  never the product line. The intermediate is the only CA that signs
  device CSRs. It lives in the factory provisioning service, itself
  backed by an HSM (eHSM-Pro or a factory-grade equivalent) — never
  as a bare file on a provisioning workstation.
- **DAC.** One certificate per device, bound to that device's
  attestation keypair and to its Vendor ID / Product ID. The DAC is
  the device's identity for its whole life; it is not re-issued on
  firmware update and it is not shared between devices.

## 3. CSR flow (factory provisioning)

1. **Key generation.** The device generates its attestation keypair
   on-device at first provisioning (secure element / on-chip key
   store where present; never generated on the provisioning host and
   copied in). The private key never leaves the device.
2. **CSR.** The device builds a Certificate Signing Request carrying
   its public key, VID/PID, and a factory-assigned serial. The CSR is
   signed with the attestation private key, proving possession.
3. **Submission.** The provisioning station forwards the CSR to the
   factory provisioning service over an authenticated channel. The
   station never sees a private key and never holds signing authority.
4. **Validation.** The service checks: CSR signature valid, VID/PID
   matches the fleet being provisioned, serial not already issued a
   DAC (re-issue of a serial is refused — a duplicate serial is a
   factory-floor incident, not a retry), fleet intermediate valid and
   unexpired.
5. **Issuance.** The per-fleet intermediate signs the DAC and returns
   it with the intermediate certificate. The device stores DAC +
   intermediate; the PAA root certificate is public and ships in the
   hub's trust store (see §5).
6. **Audit record.** Every issuance is logged (serial, VID/PID, DAC
   fingerprint, timestamp, operator/ceremony id) in the factory
   audit log. The log is append-only; a DAC with no log entry is
   treated as unissued.

## 4. Issuance and revocation

- **Issuance** happens only at the factory, only through the flow in
  §3. There is no field re-issuance path: a device that loses its DAC
  does not get a new one over the air — it is returned to the factory
  or retired. (A field re-issuance path would need its own contract;
  this note deliberately does not invent one.)
- **Lifetime.** DACs are long-lived (device lifetime) with no routine
  rotation. Expiry is a safety net, not a rotation mechanism: the
  intermediate's lifetime bounds the fleet, and the root's lifetime
  bounds the product line.
- **Revocation — two mechanisms, both required:**
  - *Attestation revocation list.* The PAA publishes a list of
    revoked DACs / revoked intermediates; the hub fetches it (see
    §5) and refuses commissioning for any DAC on it.
  - *Intermediate revocation.* Revoking a fleet intermediate kills
    every DAC under it — the fleet-level kill switch for a factory
    compromise. The root can also be rotated by ceremony, which
    invalidates the whole line; that is a product decision, not an
    operational one.
- **Compromise response.** Root compromise: ceremony rotation, new
  PAA, all fleets re-provisioned — a line-stopping event, disclosed
  per Matter Product Security 1.1 and EU CRA timelines (early warning
  within 24 h, fuller notice within 72 h of an actively exploited
  vulnerability). Intermediate compromise: revoke the intermediate,
  re-issue the fleet's DACs at the factory. Single-DAC compromise:
  add the DAC to the revocation list.

## 5. Trust chain: factory to hub DAC verification

At commissioning (BLE/PASE, Matter 1.6.1 Ch. 5), the hub verifies the
DAC before the device joins the fabric:

1. The device presents DAC + intermediate + its attestation signature
   over the commissioning challenge.
2. The hub walks the chain DAC → intermediate → PAA root in its trust
   store. Any break (unknown root, expired intermediate, signature
   mismatch) fails commissioning — fail closed, no fallback to
   unauthenticated onboarding.
3. The hub checks the DAC against the attestation revocation list it
   holds (fetched over the hub's own update channel; a hub with a
   stale list still verifies the chain, but logs the staleness —
   revocation freshness is an operational property, not a reason to
   skip the check).
4. The hub verifies the VID/PID in the DAC matches the device's
   advertised VID/PID and that the DAC's attestation signature covers
   the challenge — binding this physical device to this certificate.
5. Only then does commissioning proceed to PASE and fabric join. The
   DAC verification result (pass, chain fingerprint) is recorded in
   the hub's commissioning log.

What this note does **not** cover: the hub's trust-store update
mechanism, the revocation-list distribution channel, and the
host↔HSM command surface for the hub-side verification — each needs
its own contract, in that order.

## 6. Future work — PQC (CY5, explicitly NOT a dependency)

Matter 1.7 draft (0.9 ballot) adds PQC Device Attestation as a
**provisional** feature. Status 2026-12-03: draft signal only, no
final spec, zero PQC code in eNet, no PQC in this contract. Nothing
here depends on PQC, and **this note claims no PQC support**. When
Matter 1.7 finalises, the PQC migration is a new contract slice
(CY5): new attestation algorithms alongside the classical chain,
with the classical chain remaining valid until the spec says
otherwise. Do not read PQC into any sentence above.

## 7. Open decisions

- Factory HSM for the intermediate: eHSM-Pro at the factory, or a
  factory-grade HSM — cost vs. commonality decision, for the
  provisioning-service owner.
- Revocation-list distribution channel and hub update cadence.
- Hub trust-store update mechanism (how a rotated PAA reaches hubs
  already in the field).
- Field re-issuance: refused by design in this contract; if a product
  ever needs it, that is a new contract, not an amendment here.

## Refs

- CY3: eHSM-Pro datasheet completion — `eCAD-Hardware-Products` #120
  (merged 2026-11-30, `a0f4cd4d`); datasheet at
  `eCybersecurity_CAD_Design/security_appliances/product_datasheet.md`
- Envelope enforcement — `eos` #244; `eos/services/pkg/eos_pkg.c:1252–1315`
- SH12 (agent-surface design note, the hub side this feeds) —
  `eNet` #24 (merged 2026-12-03); H6 precedent `eNet` #23
- Matter 1.6.1 Core Specification, doc 23-27349, Ch. 5 + attestation
  chapters; Matter Product Security 1.1 (disclosure timelines)

— av_mando

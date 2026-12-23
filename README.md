# eSec

Security framework for the EmbeddedOS (EoS) platform: reusable security
services above the boot chain, and the home of the organization's security
policy.

## Status

**This repository holds no security code yet (Planned).** It contains the
organization-wide security policy, security documentation, and a docs check.
The security code that will become eSec lives in
[`eos`](https://github.com/embeddedos-org/eos), under `services/crypto/` and
`services/security/`. Whether and how that code moves here is an open proposal,
[eSec issue #5](https://github.com/embeddedos-org/eSec/issues/5).

The state of that code in `eos` (status words are from eos's maturity table,
[`docs/process/STATUS.md`](https://github.com/embeddedos-org/eos/blob/master/docs/process/STATUS.md)):

| Area (in `eos`) | State |
|---|---|
| SHA-256, SHA-512, CRC32/CRC64, AES-128/192/256 (single block, CBC) — `services/crypto/` | **Experimental.** Unit tests against published test vectors. Hand-written and not independently audited |
| Ed25519 keygen/sign/verify — `services/crypto/` | Code with unit tests: RFC 8032 known-answer tests for key generation and signing, a shared verify-vector corpus, tampered input, non-canonical `S`, and rejection of public keys outside the prime-order subgroup. Not listed in eos's maturity table |
| RSA and ECC sign/verify — `services/crypto/src/rsa_ecc_sha512.c` | **Planned; stubs today.** They refuse to run unless a build defines `EOS_ALLOW_STUB_CRYPTO` (test builds only). Not usable for real signatures |
| Keystore, ACL, secure-boot and firmware-signature helpers — `services/security/` | Keystore and ACL are **Experimental**. `test_security` covers the keystore, the ACL and secure-boot argument handling; the firmware-signature helpers have no test |
| Package signature verification — `services/pkg/eos_pkg.c` | **Experimental** (see below) |

Package signature verification checks a package only against a trust anchor
the platform supplies, through `eos_pkg_set_trust_anchor()` or the build-time
`EOS_PKG_TRUST_ANCHOR_HEX`. With neither, it refuses to verify. Only test and
bring-up builds that define `EOS_ALLOW_UNSIGNED_PKG` skip verification. `eos`
ships no key of its own. Earlier weaknesses in this path were fixed in
embeddedos-org/eos#99 and embeddedos-org/eos#120. It stays Experimental
until a platform supplies a real anchor and the signature envelope has been
exercised end to end.

The proposed replacement for the hand-written crypto is Mbed TLS through the
PSA Crypto API. That decision is
[ADR-012](https://github.com/embeddedos-org/eos/blob/master/docs/adr/ADR-012-cryptographic-provider-selection.md)
in `eos`, and its status is **Proposed**, not accepted. The evaluation is in
[docs/mbedtls-evaluation.md](docs/mbedtls-evaluation.md).

Nothing here is production-ready security. Do not rely on it to protect real
devices or data.

## What eSec is meant to own

Planned scope; none of it is implemented in this repository today:

- Crypto abstraction
- Key management
- Device identity
- Secure storage
- Capabilities and permissions
- Attestation
- Certificates and TLS integration
- TPM / secure element / HSM adapters
- TrustZone and hardware isolation adapters

## What this repository contains today

- [SECURITY.md](SECURITY.md): the coordinated vulnerability disclosure (CVD)
  policy for every repository in the embeddedos-org organization.
- [.well-known/security.txt](.well-known/security.txt): RFC 9116 security
  contact file.
- Security documentation under `docs/` (listed below).
- `ci/check_docs.py`: a docs check, plus its unit tests in
  `ci/test_check_docs.py`.
- [llms.txt](llms.txt) and [llms-full.txt](llms-full.txt): a machine-readable
  index of the security docs, and the same docs concatenated into one file.

## Where it fits in EoS

eSec is a services-tier component (Assurance domain). It depends on the `eos`
platform and is meant to hold trust, identity, policy, key management and
update metadata for the rest of the stack. Verified boot itself belongs to
`eBoot`; eSec covers security services above the boot chain.

Consumers should depend on eSec through a component manifest in the
composition layer, not by pointing at this repository directly (see the
component manifest spec, `schemas/component-v1.md` in
embeddedos-org/embeddedos-stack). This repository is deliberately not a
mirror of the `eos` sources, so the platform does not have two copies of the
same code to keep in step.

## Quick start

There is nothing to build here. The only checks are for the docs; both need
only Python 3 and its standard library:

```sh
# CI runs both commands.
# Docs check: one H1 per doc, relative links
# resolve, security.txt has Contact and an unexpired Expires.
python3 ci/check_docs.py

# Unit tests for the docs check
python3 -m unittest discover -s ci
```

To build and test the security code itself, work in
[`eos`](https://github.com/embeddedos-org/eos) and follow its build
documentation. The relevant CTest targets there are `test_crypto`,
`test_crypto_aes`, `test_crypto_sha512`, `test_crc`,
`test_crypto_ed25519_loworder`, `test_ed25519_canonical_s`,
`test_ed25519_contract`, `test_ed25519_rfc8032_kat`, `test_crypto_ecc`,
`test_crypto_rsa`, `test_crypto_failclosed` and `test_security`.
`test_crypto_failclosed` checks that the RSA and ECC stubs refuse to run; the
ECC and RSA suites check only return codes and NULL handling. None of them
test real RSA or ECC signature arithmetic.

## Repository layout

```
.
├── SECURITY.md                # Org-wide coordinated disclosure policy
├── .well-known/security.txt   # RFC 9116 contact file
├── docs/                      # Security docs
│   └── wiki/                  # Mirror of the eSec wiki pages
├── ci/                        # Docs check and its tests
├── llms.txt, llms-full.txt    # Machine-readable doc index and full text
└── .github/                   # CI, linked-issue policy, PR template
```

## Documentation

- [SECURITY.md](SECURITY.md): how to report a vulnerability
- [docs/cvd-intake.md](docs/cvd-intake.md): vulnerability report template and
  intake process
- [docs/cra-reporting.md](docs/cra-reporting.md): EU Cyber Resilience Act
  reporting triggers, channel and templates (an operational runbook, not legal
  advice)
- [docs/cra-incident-reporting-runbook.md](docs/cra-incident-reporting-runbook.md):
  step-by-step incident reporting workflow
- [docs/mbedtls-evaluation.md](docs/mbedtls-evaluation.md): evaluation of Mbed
  TLS as the crypto provider for issue #5
- [docs/mcp-hostile-protocol-hardening.md](docs/mcp-hostile-protocol-hardening.md):
  hardening notes for Model Context Protocol surfaces
- [docs/wiki/Home.md](docs/wiki/Home.md): offline copy of the wiki
- [docs/architecture/](docs/architecture/README.md): architecture documents
  (short variant; eSec has no code yet)
- [decisions/RATIFY-ADR-207.md](decisions/RATIFY-ADR-207.md): eSec's pending
  ratification record for ADR-207
- [AGENTS.md](AGENTS.md): notes for coding agents

## Security

Do not report suspected vulnerabilities in public issues. Follow
[SECURITY.md](SECURITY.md), use the template in
[docs/cvd-intake.md](docs/cvd-intake.md), or use the contact in
[.well-known/security.txt](.well-known/security.txt).

## Contributing

There is no `CONTRIBUTING.md` in this repository. Pull requests should link a
closing issue in this repository (the
[pull request template](.github/PULL_REQUEST_TEMPLATE.md) asks for
`Fixes #<issue>`, and `.github/workflows/pr-policy.yml` calls the
organization's linked-issue policy) and must pass `python3 ci/check_docs.py`
and `python3 -m unittest discover -s ci` (CI runs both once the pull request
has an approving review). Changes to the security code itself go to
[`eos`](https://github.com/embeddedos-org/eos).

## License

MIT. Copyright (c) 2024-2026 EmbeddedOS (EoS) Research Foundation. See
[LICENSE](LICENSE).

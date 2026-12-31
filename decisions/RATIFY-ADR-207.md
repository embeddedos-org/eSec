# eSec ratification record: ADR-207

## Status

| Field | Value |
| --- | --- |
| Ratifies | References org ADR-207 (eSec is a ratifying repository, role R, policy) |
| ADR text | [ADR-207](https://github.com/embeddedos-org/.github/blob/docs/ecosystem-v10-2-1/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md) on branch `docs/ecosystem-v10-2-1`; pin to a `.github` commit before acceptance |
| Local status | **Pending.** Not accepted and not rejected |
| Date | Not set |
| Deciders | TBD at G0: maintainers of the ratifying repositories (per decisions/README.md) |

This record is a draft for the eSec maintainers. It does not accept ADR-207. A
maintainer must review the consequences below and set the status before this
record counts as ratification.

## eSec-specific consequences

These are the consequences ADR-207 lists for eSec, restated as they apply here:

1. eSec is the policy owner for trust zone Z1 (trust and audit).
2. Implementation stays in `embeddedos-org/eos` (`services/crypto/`,
   `services/security/`) until the move criteria for
   [issue #5](https://github.com/embeddedos-org/eSec/issues/5) are met. Issue #5
   has no move criteria yet.
3. Trust and auditd design (EI19) builds on the crypto provider in eos ADR-012,
   which is Proposed.
4. The adoption map asks for a CODEOWNERS file (EI17 / adoption actions).
   [.github/CODEOWNERS](../.github/CODEOWNERS) exists but covers only
   `.github/workflows/`; policy documents have no code owner yet.

## Verification

- Local job: `ci.yml:docs` (runs `python3 ci/check_docs.py`). It checks the
  documents' structure and links, not the claims in this record.

## Backlog items

- EI09, EI10 (primary); EI03, EI14, EI17, EI19, EI21 (see the adoption map).

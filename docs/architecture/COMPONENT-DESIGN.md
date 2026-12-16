# eSec: component design

- Status: Proposed
- Last verified against: master at a7e75ed
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Component table

Owners: named owners and backups are open decision OD-7; the repository has no CODEOWNERS file. "eSec maintainers" below means the role, not named people. The adoption map's target owner role is "eos security maintainers (implementation) plus eSec (policy)".

| Component | Path | Responsibility | Owner |
| --- | --- | --- | --- |
| CVD policy | [SECURITY.md](../../SECURITY.md) | Organisation-wide disclosure policy: channel, response targets, scope, safe harbour, CRA readiness list, supported versions | eSec maintainers |
| Security contact | [.well-known/security.txt](../../.well-known/security.txt) | RFC 9116 `Contact`, `Expires`, `Preferred-Languages`, `Policy` | eSec maintainers |
| Security process and design documents | `docs/cvd-intake.md`, `docs/cra-reporting.md`, `docs/cra-incident-reporting-runbook.md`, `docs/mbedtls-evaluation.md`, `docs/mcp-hostile-protocol-hardening.md` | Intake template; CRA triggers, channel and runbook; provider evaluation for eos ADR-012; MCP hardening controls | eSec maintainers |
| Wiki mirror | `docs/wiki/` | Offline copy of the six wiki pages | eSec maintainers |
| Docs check and its tests | [ci/check_docs.py](../../ci/check_docs.py), [ci/test_check_docs.py](../../ci/test_check_docs.py) | H1, relative-link and `security.txt` checks; 13 `unittest` cases | eSec maintainers |
| CI and pull-request policy | `.github/workflows/ci.yml`, `.github/workflows/linked-issue.yml`, `.github/PULL_REQUEST_TEMPLATE.md` | Run the docs check; call the organisation linked-issue policy; ask for a closing issue | eSec maintainers |
| Machine-readable index | [llms.txt](../../llms.txt), [llms-full.txt](../../llms-full.txt) | Tool-facing index and the five security docs concatenated | eSec maintainers |
| Repository metadata | [README.md](../../README.md), [AGENTS.md](../../AGENTS.md), [LICENSE](../../LICENSE), `.gitignore` | Status, planned scope, layout, agent notes, licence, ignore rules | eSec maintainers |
| Architecture set | `docs/architecture/` | This document set | eSec maintainers |

## Public interfaces

- **Disclosure intake.** The private advisory URL `https://github.com/embeddedos-org/eSec/security/advisories/new`, published in [.well-known/security.txt](../../.well-known/security.txt) `Contact` and [SECURITY.md](../../SECURITY.md); the fallback is a public issue titled "Security contact request" with no technical details. Every embeddedos-org repository points here ([SECURITY.md](../../SECURITY.md), "Scope").
- **Report format.** The section layout of [docs/cvd-intake.md](../cvd-intake.md): Affected component, Description, Reproduction, Impact, Suggested fix, Reporter, Triage notes.
- **Docs-check command.** `python3 ci/check_docs.py` (exit 0 or 1) and the importable functions `doc_files`, `prose_lines`, `check_h1`, `check_links`, `check_security_txt` and `main` in [ci/check_docs.py](../../ci/check_docs.py), which the tests import.
- **Test command.** `python3 -m unittest discover -s ci` ([README.md](../../README.md), "Quick start").
- **Pull-request contract.** `Fixes #<same-repository issue number>` in the body ([.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md)), graded by the reusable linked-issue policy ([.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml)).
- **No code API.** The planned C API surface (`eos/crypto.h`, `eos/security.h`) lives in eos ([docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) §1 and §4).

## Component diagram

```mermaid
flowchart TB
  subgraph POLICY["Policy and contact"]
    SEC["SECURITY.md"]
    TXT[".well-known/security.txt"]
  end
  subgraph DOCS["Security process and design documents"]
    INTAKE["docs/cvd-intake.md"]
    CRA["docs/cra-reporting.md"]
    RUN["docs/cra-incident-reporting-runbook.md"]
    EVAL["docs/mbedtls-evaluation.md"]
    MCP["docs/mcp-hostile-protocol-hardening.md"]
  end
  subgraph MIRROR["Derived copies"]
    WIKI["docs/wiki/*.md"]
    LLMS["llms.txt, llms-full.txt"]
  end
  subgraph CHECK["Verification"]
    CHK["ci/check_docs.py"]
    TST["ci/test_check_docs.py"]
  end
  subgraph WF["Workflows"]
    CI[".github/workflows/ci.yml"]
    LI[".github/workflows/linked-issue.yml"]
    PRT[".github/PULL_REQUEST_TEMPLATE.md"]
  end
  SEC -->|"Policy field"| TXT
  SEC --> INTAKE
  CRA --> RUN
  RUN --> INTAKE
  CRA --> TXT
  DOCS -->|"hand-concatenated"| LLMS
  CI --> CHK
  CHK -->|"check_security_txt"| TXT
  CHK -->|"check_h1, check_links"| DOCS
  CHK --> WIKI
  TST -->|"imports"| CHK
  PRT -.->|"Fixes #n"| LI
```

## Subsystems

### CVD policy

- **Path:** [SECURITY.md](../../SECURITY.md).
- **Responsibility:** the organisation's coordinated vulnerability disclosure policy. It covers "all repositories in the embeddedos-org GitHub organization", with the archived `embeddedos-org.github.io` site and third-party dependency flaws out of scope.
- **Interface:** sections "Reporting a vulnerability" (preferred private advisory; fallback "Security contact request" issue), "What happens next" (acknowledgement 2 business days, triage 7 days, fix 30 days for High/Critical and 90 days for others, public disclosure after the fix or 90 days), "Scope", "Safe harbor", "EU Cyber Resilience Act readiness" (lists the policy, the intake template, `security.txt`, per-build CycloneDX SBOMs and CISA KEV screening) and "Supported versions" (fixes on default branches; 6 months of backports for release branches once releases exist). The targets are stated as goals, not guarantees.
- **Internal structure:** one Markdown file, six H2 sections. It is not scanned by the docs check (the check covers `docs/**` and the root README; [AGENTS.md](../../AGENTS.md) says so).
- **Dependencies:** [docs/cvd-intake.md](../cvd-intake.md), [.well-known/security.txt](../../.well-known/security.txt); the "CISA KEV screening" line refers to a reusable workflow in `.github` that this repository does not call.
- **Tests:** none.

### Security contact

- **Path:** [.well-known/security.txt](../../.well-known/security.txt).
- **Responsibility:** the RFC 9116 contact that makes the intake findable before an incident ([docs/cra-reporting.md](../cra-reporting.md), "Standing artifact").
- **Interface:** four fields: `Contact` (the eSec advisory URL), `Expires: 2027-10-04T00:00:00.000Z`, `Preferred-Languages: en`, `Policy` (the `SECURITY.md` URL on `master`).
- **Internal structure:** plain `key: value` lines; no signature block.
- **Dependencies:** none; it is read by `check_security_txt()`.
- **Tests:** checked on every CI run by [ci/check_docs.py](../../ci/check_docs.py); the `Expires` parser has three unit tests (`SecurityTxtExpiresTest`).

### Security process and design documents

Five independent documents under `docs/`. Each is reconciled with the org design in [README.md](README.md#repository-local-adrs-and-design-documents).

| Document | Responsibility | Structure | Depends on |
| --- | --- | --- | --- |
| [docs/cvd-intake.md](../cvd-intake.md) | Reporter-facing template copied into a private advisory; "unknown" is allowed, blank is not | Affected component (repository, version/commit, board/target, configuration); Description; Reproduction; Impact; Suggested fix; Reporter (credit, contact, disclosure preference); Triage notes (reproduced, severity, fix PR, CVE, advisory published) | [SECURITY.md](../../SECURITY.md) |
| [docs/cra-reporting.md](../cra-reporting.md) | What triggers a CRA report, who files, standing artifacts | "The clock" (24 hours, 72 hours, 14 days after a fix; full obligations from 2027-12-11); "The trigger" (CISA KEV listing as standing trigger, other credible evidence); "The channel, and who files" (ENISA single reporting platform; product security lead role with a named deputy); "Standing artifact: `security.txt`" (template); "Supporting regime" (SBOM, five-year update support); worked hypothetical timeline; "What this page is not" | [cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md), [SECURITY.md](../../SECURITY.md), embeddedos-stack `docs/kev-gate.md` (not in this repository) |
| [docs/cra-incident-reporting-runbook.md](../cra-incident-reporting-runbook.md) | Step-by-step maintainer workflow once triage confirms a report | §1 three deadlines from triage confirmation; §2 classification (actively exploited, severe incident, non-severe); §3 mapping of CRA fields to intake sections; §4 seven runbook steps (timestamp, classify, 24-hour notice, fix in parallel, 72-hour update, 14-day final report, close the loop); §5 standing readiness checklist (named account owner and deputy, triage fields, `ebuild sbom`, yearly review); §6 not legal advice | [docs/cvd-intake.md](../cvd-intake.md), [SECURITY.md](../../SECURITY.md) |
| [docs/mbedtls-evaluation.md](../mbedtls-evaluation.md) | Input to eSec#5 milestone 1 and eos ADR-012 (Proposed); moves no code | §1 inventory of eos `services/crypto` files; §2 Mbed TLS 3.x capability map (3.6.4 LTS named as the recommended release in October 2026); §3 capability comparison; §4 four swap criteria; §5 threat-model note; §6 recommendation and the five milestone 1 changes, all in eos | eos ADR-012, eSec#5 |
| [docs/mcp-hostile-protocol-hardening.md](../mcp-hostile-protocol-hardening.md) | Written policy for Model Context Protocol surfaces, "hostile-by-default" | Controls 1 to 6 (allowlisted servers, pinned versions, credential isolation, upstream redaction, no implicit intra-network trust, command allowlists); six attack classes mapped to those controls; evidence links; trust-track input; KEV/CRA input; appendices adding controls 7 (pinned authorization-server identity), 8 (no authentication fallback, bounded sessions) and 9 (responses and tasks keyed by connection) | EoSim `docs/mcp-gateway-eval.md` (not in this repository) |

Tests: none of the five has content tests; all five are scanned by the docs check for one H1 and resolvable relative links.

```mermaid
flowchart LR
  REPORT["Report arrives"] --> INTAKE["cvd-intake.md sections"]
  INTAKE --> TRIAGE["Triage notes in the advisory"]
  TRIAGE --> CLASS{"Runbook §2: actively exploited or severe?"}
  CLASS -->|"no"| CVD["Normal CVD fix flow (SECURITY.md)"]
  CLASS -->|"yes"| CLOCK["cra-reporting.md clock: 24 h, 72 h, 14 d"]
  CLOCK --> FIELDS["Runbook §3: CRA fields from intake sections"]
  FIELDS --> ENISA["ENISA single reporting platform"]
  KEV["KEV listing (cra-reporting.md trigger)"] --> CLASS
```

### Wiki mirror

- **Path:** `docs/wiki/` — [Home.md](../wiki/Home.md), [Getting-Started.md](../wiki/Getting-Started.md), [Development.md](../wiki/Development.md), [Security.md](../wiki/Security.md), [FAQ.md](../wiki/FAQ.md), [_Sidebar.md](../wiki/_Sidebar.md).
- **Responsibility:** "byte-for-byte mirror of the eSec wiki sources for offline reference"; the source tree stays authoritative ([AGENTS.md](../../AGENTS.md), "Wiki mirror").
- **Interface:** GitHub-wiki extensionless links whose target is a bare page name such as `Home`; `_Sidebar.md` is the navigation list.
- **Internal structure:** generated pages that record the inspected commit `7eecc2a` ([docs/wiki/Home.md](../wiki/Home.md), "Source snapshot").
- **Dependencies:** none.
- **Tests:** the docs check resolves extensionless links to `<page>.md` and exempts `docs/wiki/_Sidebar.md` from the one-H1 rule (`H1_EXEMPT`).
- **Status:** superseded by the source tree; the stale statements are tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25).

### Docs check and its tests

- **Paths:** [ci/check_docs.py](../../ci/check_docs.py) (188 lines), [ci/test_check_docs.py](../../ci/test_check_docs.py) (144 lines).
- **Responsibility:** the repository's only automated verification: every document under `docs/` and the root README has exactly one H1, every relative link resolves to a file, and `.well-known/security.txt` carries `Contact` and an unexpired RFC 3339 `Expires`. The module docstring states that an expired `security.txt` "silently breaks the CRA reporting path", so expiry is a hard failure.
- **Public interface:** `main()` returns 0 or 1 and is called through `sys.exit(main())`; the check functions return lists of error strings.
- **Internal structure:**

| Name | Kind | Behaviour |
| --- | --- | --- |
| `REPO_ROOT`, `DOCS_DIR`, `SECURITY_TXT` | constants | Paths derived from the script location; the tests override `REPO_ROOT` and `SECURITY_TXT` |
| `H1_EXEMPT` | constant | `{docs/wiki/_Sidebar.md}` |
| `LINK_RE` | regex | `\[[^\]]*\]\(([^)\s]+)\)`: inline Markdown links |
| `ABS_URL_RE` | regex | A URI scheme prefix; such links are skipped |
| `FENCE_RE` | regex | Up to three spaces, then three or more backticks or tildes |
| `RFC3339_DATE_TIME_RE` | regex | RFC 3339 §5.6 date-time with `Z` or a numeric offset; `t`, `z` and a space separator allowed |
| `doc_files()` | function | Walks `docs/` in sorted order and adds the root `README.md` |
| `prose_lines(path)` | generator | Yields `(line number, text)` outside fenced blocks; a fence closes on the same character with at least the same length; an unclosed fence runs to the end of the file (CommonMark) |
| `check_h1(path, rel)` | function | Counts prose lines matching `^ {0,3}#` followed by a space; exactly one required unless exempt |
| `check_links(path, rel)` | function | Skips absolute URLs and pure anchors, strips fragments, resolves root-relative links against `REPO_ROOT`, and accepts an extensionless link when `<target>.md` exists |
| `check_security_txt()` | function | Parses non-comment `key: value` lines (first value wins, keys lower-cased); requires `contact` and `expires`; matches the RFC 3339 shape before `datetime.fromisoformat`; compares with `datetime.now(timezone.utc)` |
| `main()` | function | Runs `check_security_txt()` once, then `check_h1` and `check_links` for each file, prints `OK` or `FAIL` with the list |

```mermaid
flowchart TD
  MAIN["main()"] --> FILES["doc_files(): docs/**.md + README.md"]
  FILES -->|"empty"| NODOCS["stderr FAIL, return 1"]
  FILES --> STXT["check_security_txt()"]
  STXT --> LOOP["for each file"]
  LOOP --> H1["check_h1(path, rel)"]
  LOOP --> LNK["check_links(path, rel)"]
  H1 --> PL["prose_lines(path): skip fenced blocks"]
  LNK --> PL
  LNK --> RES{"target resolves?"}
  RES -->|"file, or extensionless + .md"| OKL["no error"]
  RES -->|"no"| ERRL["dangling relative link error"]
  STXT --> FLD{"contact and expires present?"}
  FLD --> RFC{"RFC 3339 shape and parse?"}
  RFC --> FUT{"later than now (UTC)?"}
  MAIN --> OUT{"any errors?"}
  OUT -->|"yes"| FAIL["FAIL list, return 1"]
  OUT -->|"no"| PASS["OK line, return 0"]
```

- **Dependencies:** Python standard library only (`os`, `re`, `sys`, `datetime`); the tests add `tempfile` and `unittest`.
- **Tests:** 13 cases in three classes. `FencedCodeTest` (8): a `#` comment in a shell block is not an H1; tilde and longer backtick fences; link syntax inside a code block is not checked; prose is still checked; an indented H1 is detected; an indented duplicate H1 is caught; four-space indent is not an H1; an unclosed fence hides the rest. `SecurityTxtExpiresTest` (3): RFC 3339 forms pass; ISO 8601 forms outside RFC 3339 fail; a past date fails. `RootRelativeLinkTest` (2): a root-relative link resolves inside the repository; a root-relative link to a missing file fails. `main()` and `doc_files()` are exercised only by running the script. A local run at a7e75ed on 2026-12-16 (Python 3.15.0) printed `Ran 13 tests ... OK`; CI does not run them.

### CI and pull-request policy

- **Paths:** [.github/workflows/ci.yml](../../.github/workflows/ci.yml), [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml), [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md).
- **Responsibility:** run the docs check on push and pull request to `master`; grade every pull request for a closing issue.
- **Interface:** workflow "CI", job `docs` ("Docs check"); workflow "Linked issue policy", job `policy`; template sections Summary, Closing issue, Validation.
- **Internal structure:** `ci.yml` has one job with three steps (`actions/checkout@v4`, `actions/setup-python@v5` with `python-version: "3.13"`, `python3 ci/check_docs.py`). `linked-issue.yml` triggers on `pull_request` types `opened`, `edited`, `reopened`, `synchronize`; keys `concurrency` on the pull-request number with `cancel-in-progress: true`; and calls `embeddedos-org/.github/.github/workflows/linked-issue-policy.yml` at commit `9c70a2440f2cfca5551523fc0a18d7e77bf31ab3` with `policy_ref` set to the same commit. Its header comment records why it uses `pull_request` (issue #17, embeddedos-org/.github#29).
- **Dependencies:** GitHub-hosted `ubuntu-latest` runner; the `.github` reusable workflow.
- **Tests:** none of their own; the policy verdict logic lives in `.github`.

### Machine-readable index

- **Paths:** [llms.txt](../../llms.txt) (33 lines), [llms-full.txt](../../llms-full.txt) (767 lines).
- **Responsibility:** a tool-facing summary and the five security documents in one file.
- **Interface:** `llms.txt` sections "Docs" and "Machine-readable"; `llms-full.txt` lists its sources in order and separates them with `# === <path> ===` lines.
- **Internal structure:** `llms-full.txt` is "generated by hand from the sources" and asks that it be updated in the same commit as a source change. At a7e75ed each of its five sections is byte-identical to its source (compared on 2026-12-16).
- **Dependencies:** the five `docs/*.md` files.
- **Tests:** none; neither file is scanned by the docs check. The `llms.txt` statement about eos ADR-012 is tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25).

### Repository metadata

- **Paths:** [README.md](../../README.md), [AGENTS.md](../../AGENTS.md), [LICENSE](../../LICENSE), `.gitignore`.
- **Responsibility:** status and planned scope (README "Status", "What eSec is meant to own": crypto abstraction, key management, device identity, secure storage, capabilities and permissions, attestation, certificates and TLS, TPM/secure element/HSM adapters, TrustZone and hardware isolation adapters); quick start; layout; agent notes; MIT licence.
- **Internal structure:** README has ten H2 sections; AGENTS.md four. `.gitignore` already lists C and Python build outputs (`build/`, `dist/`, `*.o`, `*.a`, `*.so`, `__pycache__/`, `*.py[cod]`, `.venv/`, `.DS_Store`), although neither kind of build exists yet.
- **Dependencies:** none.
- **Tests:** README is scanned by the docs check; AGENTS.md is not. AGENTS.md says "there are no tests" (gap below).

### Architecture set

`docs/architecture/` holds these eight files. They are scanned by the docs check like every other file under `docs/`; with them present the check reports `OK: 20 docs checked, one H1 each, all relative links resolve` (local run, 2026-12-16).

## Extension points

- New security documents under `docs/` are picked up by the docs check automatically (`doc_files()` walks the whole tree).
- New `security.txt` fields need no code change; new mandatory fields need an entry in the `("contact", "expires")` tuple in `check_security_txt()`.
- A new source document must be added to the source list and body of [llms-full.txt](../../llms-full.txt) by hand.
- Target: Z1 units are listed in `gateway.units[]` of the EC01 profile with name, owner, zone, dependencies, readiness and restart (EI19).

## Current state

The repository has documentation components and one verification script; no runtime component exists ([AGENTS.md](../../AGENTS.md)). The README lists the planned scope and states that none of it is implemented here ([README.md](../../README.md), "What eSec is meant to own").

## Target state (v10.2.1)

Target components, from `architecture.md` §5.1, the end-to-end flow authority table and the capability register. None is implemented.

| Unit or role | Zone | Flows | Design source | Backlog |
| --- | --- | --- | --- | --- |
| `eos-trustd` identity and policy | Z1 | flow F06, flow F07 (decide); flow F27 (enrol); deny flow F29 | `architecture.md` §5.1; ADR-207 decision 5; register C02, C07 | EI19 |
| `eos-auditd` audit | Z1 | flow F17 (append); deny audit deletion (flow F29) | `architecture.md` §5.1; register C12, S2-36 | EI19 |
| Maintenance approval | Z1 to Z4 | flow F18 | flow matrix | EI10 |
| Trust epoch and keys | Z1, consumed in Z4 and Z0 | flow F19 | end-to-end flow stage 11; register HW19, V1040 | EI10 |
| `eos-mcpd` (optional, shared with eFlow) | Z3 boundary | flow F13 | `architecture.md` §5.1 | EI14 |
| PKI, certificate lifecycle, TLS policy, secrets references, hardware trust and attestation adapters, secure storage, redaction | Z1 or library | none in the flow matrix | register A05, C01, C03, C04, C05, C06, D03, E06 | none (README gap 2) |
| Policy owner for ADR-207 | n/a | n/a | ADR-207 ratification table | EI17 (record) |

```mermaid
flowchart LR
  API["eos-apid Z2"] -->|"flow F06"| TRUSTD["eos-trustd: identity and policy (Z1, target)"]
  WF["Durable workflow Z2 (OD-9)"] -->|"flow F07: exact args"| TRUSTD
  TRUSTD -->|"scoped decision"| WF
  TRUSTD -->|"flow F17"| AUDITD["eos-auditd: append-only audit (Z1, target)"]
  FAC["Factory role Z4"] -->|"flow F27"| TRUSTD
  TRUSTD -->|"flow F18"| UPD["eos-updated Z4"]
  TRUSTD --> PROV["eos ADR-012 crypto provider (Proposed)"]
  Z3["Any Z3 component"] -.->|"flow F29 denied"| AUDITD
```

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No first design record for `eos-trustd` or `eos-auditd` | No source or design file for either unit in this repository; EI19 acceptance criteria | EI19 ([eos#629](https://github.com/embeddedos-org/eos/issues/629)) |
| eSec-owned register entries for PKI, certificates, TLS policy, secrets, hardware trust, attestation, secure storage, redaction, firewall policy, privacy policy, threat validation and the default-deny matrix have no unit and no backlog item | [README.md](README.md#design-flow-traceability) register rows; `architecture.md` §5.1 | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) ([README.md](README.md#gaps) gap 2) |
| eSec is a co-owner of EI03 but no acceptance criterion names an eSec deliverable | EI03 `owner_role` "hardware + eSec + ebuild maintainers"; its acceptance criteria cover rights labels, receipts and eligibility only | EI03 ([ePhysicalAI-PCB-Hardware-Designs#150](https://github.com/embeddedos-org/ePhysicalAI-PCB-Hardware-Designs/issues/150)) |
| AGENTS.md says "there are no tests", but `ci/test_check_docs.py` holds 13 | [AGENTS.md](../../AGENTS.md), "Build / test / lint"; [ci/test_check_docs.py](../../ci/test_check_docs.py) | tracked in [eSec#25](https://github.com/embeddedos-org/eSec/issues/25) ([README.md](README.md#gaps) gap 5) |

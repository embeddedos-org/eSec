# eSec — agent notes

Placeholder repository (Status: Planned). No implementation or build manifests
exist on `master` yet. The repository holds the org security policy
(`SECURITY.md`, `.well-known/security.txt`) and security docs under `docs/`.
A docs workflow checks those docs, `decisions/`, the README, `SECURITY.md`,
this file and `security.txt`. The code that will become eSec lives in
[`embeddedos-org/eos`](https://github.com/embeddedos-org/eos) at
`services/security/` and `services/crypto/`. See [README.md](README.md).

## Build / test / lint

There is no build: no manifest (`package.json`, `pyproject.toml`,
`CMakeLists.txt`) and no product source code. CI (`.github/workflows/ci.yml`)
runs two verified commands. The first is the docs check:

```sh
python3 ci/check_docs.py
```

It needs only the Python standard library. It checks that each doc under
`docs/` and `decisions/`, the README, `SECURITY.md` and this file has one H1,
that relative links resolve, and that
`.well-known/security.txt` has `Contact` and `Expires` and has not expired.

The second is the docs check's own unit tests:

```sh
python3 -m unittest discover -s ci
```

Do not invent other commands.

## Contributing

No `CONTRIBUTING.md` exists. Keep changes scoped and follow the repository's
automation and review requirements.

- Do not add GitHub Actions workflow files. This repository may only have the workflow files listed in governance/workflows.json in embeddedos-org/.github (ci.yml, pr-policy.yml, codeql.yml, scorecard.yml, scheduled.yml, release.yml, docs.yml). Add a job to one of those files; CI's workflow-guard job fails on any other file.

## Security

[SECURITY.md](SECURITY.md) is the coordinated vulnerability disclosure policy
for the whole organization; [docs/cvd-intake.md](docs/cvd-intake.md) is the
report template and [.well-known/security.txt](.well-known/security.txt) the
RFC 9116 contact file. Do not report suspected vulnerabilities in public
issues.

## Wiki mirror

`docs/wiki/` is a byte-for-byte mirror of the eSec wiki sources for offline
reference. The wiki and the source tree remain authoritative.

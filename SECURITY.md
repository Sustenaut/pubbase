# Security

## Reporting a vulnerability

<!-- pubrules:begin report -->

Report it privately through GitHub: [report a vulnerability](https://github.com/Sustenaut/pubbase/security/advisories/new) (the repository's Security tab, "Report a vulnerability"). Please don't open a public issue for it.

Say which version is affected, how to reproduce it, and what an attacker could do.

<!-- pubrules:end report -->

## Supported versions

<!-- pubrules:begin versions -->

Releases are cut only from `main`, with pubrel. A fix is released as the next version of `pubbase`. Earlier versions get no separate fixes.

<!-- pubrules:end versions -->

## What pubbase protects against

`confined()` keeps a path given from outside within the working directory, a
temporary directory or a directory the caller adds, with symbolic links followed
first. It raises an error for any other path, as `json_object()` does for text that
isn't a JSON object. pubbase depends on nothing else.

The path is checked at that moment. Someone who can change the directory afterwards
can still swap a file for a link. The system's temporary directory is always
allowed, and others may write there. A program started in `/` has every path in its
working directory. `blocks` hands back a settings block it can't read as it is, for
the caller to check.

## What is checked

<!-- pubrules:begin checks -->

| CI checks | Pull request | Merge queue | Push to `main` |
|---|---|---|---|
| The tests pass (`make functional`), and the files pubrules manages are current | yes | yes | yes |
| The Python advisories for the locked dependencies | yes | yes | yes |
| OSV-Scanner: known vulnerabilities in the locked dependencies | yes | yes | yes |
| GitHub's review of the dependencies a change adds | yes | yes | no |
| SonarQube Cloud's scan, which on `main` only reports | yes | no | yes |

CI may skip a check that already passed on the same files. CI may also skip checks for a change to only `audit/`, `docs/`, the changelog, change notes and a release's records and version lines, where no code names what changed.

`ci.yml` has these jobs too:

- `release`, on a pull request, runs `pubrel check`, which holds that a change to the code records what it changes and that a release is signed and has the version its changes require. On a push to `main` it tags the version that was released, which it has the right to do.

The other workflows:

- `third-party.yml` runs on a pull request.
- `wheel.yml` runs when a release is published and when a person starts it.

<!-- pubrules:end checks -->

## How a release is made

<!-- pubrules:begin releases -->

`pubrel prepare` makes a release's signed record and a pull request that carries it. The release is tagged once that is merged into `main`.

The release's record is signed with a key release.json lists for `schryer`. release.json names no security check to run as the release is cut. CI audits the locked dependencies before that, on every pull request. The record states: built files.

`wheel.yml` builds the wheel from the release's tag and attaches it to the release on GitHub. It uploads the same file to PyPI by trusted publishing, so no PyPI token is stored.

What each release's record holds is in [CHANGELOG.md](https://github.com/Sustenaut/pubbase/blob/main/CHANGELOG.md).

<!-- pubrules:end releases -->

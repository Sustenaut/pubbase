# pubbase

The bottom tier of the pub* tools: small helpers that several of them need,
on Python's standard library only. Each helper is a *cublet* (a code publet) with its own
contract, tests and id, so a tool that uses only some cublets can tell whether a
new pubbase changes anything it uses.

```python
from pubbase import Refused, canonical, confined, upgrade

report = confined(args.report, "the report")          # Outside unless in the working or temporary directory
same = canonical(a) == canonical(b)                   # one text for a JSON value
block = upgrade(config["deploy"], {1: v1_to_v2})      # a versioned block at its newest shape
```

pubbase never exits, prints or logs. It raises `Refused` (a `ValueError`),
whose `code` names the kind, and a tool turns that into its own way of
stopping:

```python
try:
    path = confined(given, "the report")
except Refused as refusal:
    sys.exit(f"pubrules: {refusal}")
```

## Installing

<!-- pubrules:begin install -->

From PyPI:

```sh
pip install pubbase
```

It installs the command `pubbase`.

<!-- pubrules:end install -->

## Cublets

| Cublet | What it does | Contract | Tests |
|---|---|---|---|
| `paths` | `confined(path, what, also=())`: a path from outside, resolved, only inside the working directory, the temporary directory, `RUNNER_TEMP` or `also` | [SPEC](cublets/paths/SPEC.md) | [scenarios](tests/features/paths.feature) |
| `canonical` | `canonical(value)`: one text for a JSON value, keys sorted, no spaces | [SPEC](cublets/canonical/SPEC.md) | [vectors](cublets/canonical/vectors.json) |
| `blocks` | `version_of`, `upgrade(block, steps)`, `upgraded(config, name, steps)`: a versioned config block brought to its newest shape | [SPEC](cublets/blocks/SPEC.md) | [vectors](cublets/blocks/vectors.json) |
| `files` | `json_object(path)`: the JSON object a UTF-8 file holds, or `Missing`, `NotJson`, `NotObject` | [SPEC](cublets/files/SPEC.md) | [scenarios](tests/features/files.feature) |
| `env` | `env_name(name)`: the environment variable a name is exported under (upper case, `-` to `_`) | [SPEC](cublets/env/SPEC.md) | [vectors](cublets/env/vectors.json) |
| `ids` | `digest`, `source_id`, `implementation_id`, `interface_id`, `behaviour_id`, `contract_id`, `python_surface`: the rules every package's cublet ids follow | [SPEC](cublets/ids/SPEC.md) | [vectors](cublets/ids/vectors.json) |
| `errors` | `Refused`, `Outside`, `NotJson`, `Missing`, `NotObject`, `NotPython`, each with a `code` | [SPEC](cublets/errors/SPEC.md) | [scenarios](tests/features/errors.feature) |

A cublet is one module. Its tests are data vectors where its behaviour is a
function of its input, so that the same vectors can later prove a cublet in
another language behaves the same, and scenarios where it touches the system.

Vectors keep three things apart ([format 2](cublets/VECTORS.md)): the
operations a cublet offers (parameters and result as JSON Schema), its rules
(one sentence each, with a stable id), and the cases that pin every rule.
One generic runner runs every cublet's cases, and a form check refuses a
malformed file ([Checks](cublets/VECTORS.md#checks)), such as one with a rule
no case pins.

## Cublet ids

Each cublet has five ids and a tier, recorded in `src/pubbase/cublets.json`
(format 3) and shipped in the wheel. The record is in no commit: `make venv`, CI
and the wheel's build make it, and each release records its SHA-256. Cublet `ids` holds the rules, the same for
every package: pubdep counts other packages' cublets with it.

- **source:** its module;
- **implementation:** its source and the implementation ids of the cublets it
  uses (`cublets/NAME/cublet.json`'s `uses`), so a change deep inside reaches
  every cublet above it;
- **interface:** its public surface, names and signatures;
- **behaviour:** its tests (vectors or scenarios): a change here is an output
  change;
- **contract:** its SPEC.md.

Comparing two records says what kind of change each cublet had: only what it
uses (implementation alone), its code (source), its surface (interface) or its
outputs (behaviour). Every pubbase cublet is tier 0.

```sh
python -m pubbase cublets            # each cublet and its implementation id
python -m pubbase cublets --json     # cublets.json, as this pubbase was built with it
python -m pubbase cublets --write    # in a checkout: write cublets.json
python -m pubbase cublets --check    # in a checkout: fail when it is out of date
```

CI makes the record again and runs the check, which fails when a cublet's `uses` differ from the
pubbase modules its module imports, when it imports anything outside the
standard library, or when it uses a cublet of a higher tier.

## What may go in

A cublet enters only when two or more pub* packages need it and it knows
nothing about Sustenaut's config shapes or services. `read_config`, for
instance, knows pubrules.json's name, so it stays out. pubbase has no
dependencies and never will: every pub* package sits above it.

## Development

```sh
make venv        # .venv, hash-locked from tests/requirements.lock
make functional  # the Gherkin suite, with coverage
./pubrules sync --check
```

## Versioning

<!-- pubrules:begin versioning -->

pubrel works out each release's version from what changed since the last one. From 1.0, a change that breaks what users rely on raises the major version, an addition the minor version and a fix the patch version. Below 1.0 each moves one place: at `0.y.z`, a break raises `y`, and anything else raises `z`.

What each release changed is in [`CHANGELOG.md`](https://github.com/Sustenaut/pubbase/blob/main/CHANGELOG.md).

<!-- pubrules:end versioning -->

## Minimum Python version

<!-- pubrules:begin minimum -->

The oldest Python version it runs on is `requires-python` in [`pyproject.toml`](https://github.com/Sustenaut/pubbase/blob/main/pyproject.toml).

<!-- pubrules:end minimum -->

## Security

<!-- pubrules:begin security -->

Please report a vulnerability [privately](https://github.com/Sustenaut/pubbase/security/advisories/new), not in a public issue. [`SECURITY.md`](https://github.com/Sustenaut/pubbase/blob/main/SECURITY.md) says what is checked, and what it doesn't protect against.

<!-- pubrules:end security -->

## Licence

<!-- pubrules:begin licence -->

Licensed under Apache-2.0: see [`LICENSE`](https://github.com/Sustenaut/pubbase/blob/main/LICENSE).

<!-- pubrules:end licence -->

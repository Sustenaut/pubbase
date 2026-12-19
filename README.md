# pubbase

The bottom tier of the pub* tools: small helpers that several of them need,
on Python's standard library only. Each helper is an *item* with its own
contract, tests and id, so a tool that uses only some items can tell whether a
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

## Items

| Item | What it does | Contract | Tests |
|---|---|---|---|
| `paths` | `confined(path, what, also=())`: a path from outside, resolved, only inside the working directory, the temporary directory, `RUNNER_TEMP` or `also` | [SPEC](items/paths/SPEC.md) | [scenarios](tests/features/paths.feature) |
| `canonical` | `canonical(value)`: one text for a JSON value, keys sorted, no spaces | [SPEC](items/canonical/SPEC.md) | [vectors](items/canonical/vectors.json) |
| `blocks` | `version_of`, `upgrade(block, steps)`, `upgraded(config, name, steps)`: a versioned config block brought to its newest shape | [SPEC](items/blocks/SPEC.md) | [vectors](items/blocks/vectors.json) |
| `files` | `json_object(path)`: the JSON object a UTF-8 file holds, or `Missing`, `NotJson`, `NotObject` | [SPEC](items/files/SPEC.md) | [scenarios](tests/features/files.feature) |
| `env` | `env_name(name)`: the environment variable a name is exported under (upper case, `-` to `_`) | [SPEC](items/env/SPEC.md) | [vectors](items/env/vectors.json) |
| `ids` | `digest`, `source_id`, `implementation_id`, `interface_id`, `behaviour_id`, `contract_id`, `python_surface`: the rules every package's item ids follow | [SPEC](items/ids/SPEC.md) | [vectors](items/ids/vectors.json) |
| `errors` | `Refused`, `Outside`, `NotJson`, `Missing`, `NotObject`, `NotPython`, each with a `code` | [SPEC](items/errors/SPEC.md) | [scenarios](tests/features/errors.feature) |

An item is one module. Its tests are data vectors where its behaviour is a
function of its input, so that the same vectors can later prove an item in
another language behaves the same, and scenarios where it touches the system.

Vectors keep three things apart ([format 1](items/VECTORS.md)): the
operations an item offers (parameters and result as JSON Schema), its rules
(one sentence each, with a stable id), and the cases that pin every rule.
One generic runner runs every item's cases, and a form check refuses a
malformed file ([Checks](items/VECTORS.md#checks)), such as one with a rule
no case pins.

## Item ids

Each item has five ids and a tier, recorded in `src/pubbase/items.json`
(format 2) and shipped in the wheel. Item `ids` holds the rules, the same for
every package: pubdep counts other packages' items with it.

- **source:** its module;
- **implementation:** its source and the implementation ids of the items it
  uses (`items/NAME/item.json`'s `uses`), so a change deep inside reaches
  every item above it;
- **interface:** its public surface, names and signatures;
- **behaviour:** its tests (vectors or scenarios): a change here is an output
  change;
- **contract:** its SPEC.md.

Comparing two records says what kind of change each item had: only what it
uses (implementation alone), its code (source), its surface (interface) or its
outputs (behaviour). Every pubbase item is tier 0.

```sh
python -m pubbase items            # each item and its implementation id
python -m pubbase items --json     # items.json, as this pubbase was built with it
python -m pubbase items --write    # in a checkout: write items.json
python -m pubbase items --check    # in a checkout: fail when it is out of date
```

The suite runs the check, so a pull request that changes an item without
writing items.json fails. It also fails when an item's `uses` differ from the
pubbase modules its module imports, when it imports anything outside the
standard library, or when it uses an item of a higher tier.

## What may go in

An item enters only when two or more pub* packages need it and it knows
nothing about Sustenaut's config shapes or services. `read_config`, for
instance, knows pubrules.json's name, so it stays out. pubbase has no
dependencies and never will: every pub* package sits above it.

## Development

```sh
make venv        # .venv, hash-locked from tests/requirements.lock
make functional  # the Gherkin suite, with coverage
./pubrules sync --check
```

Licensed under the Apache License 2.0.

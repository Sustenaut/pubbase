# Vectors, format 1

An item whose behaviour is a function of its input pins it down in
`items/NAME/vectors.json`. The file is plain data, so any language and any
delivery (a native module, a crate, a WebAssembly component) runs the same
cases through one generic runner. It holds three things, kept apart:

```json
{
  "format": 1,
  "item": "env",
  "operations": {"env_name": {"parameters": {"name": {"type": "string"}}, "result": {"type": "string"}}},
  "rules": [{"id": "env.hyphens", "text": "Each `-` becomes `_`."}],
  "cases": [{"name": "a hyphenated name", "operation": "env_name", "rules": ["env.hyphens"],
             "input": {"name": "github-token"}, "output": "GITHUB_TOKEN"}]
}
```

## Operations: the interface

Each key is an operation the item offers, named as the item's code names it.

- `parameters`: each parameter by name, in the order the operation takes them,
  as a JSON Schema. A case gives every parameter, by name.
- `result`: the result as a JSON Schema.
- `errors`: the error codes (item `errors`) the operation may refuse with.
  None listed: it never refuses.
- `unchanged`: parameters the operation must never change. The runner checks
  each after every case, so they are parameters without an encoding.

A runner honours this subset of JSON Schema: `type` (one name or a list),
`items`, `additionalProperties` and `x-encoding`. An empty schema means any
JSON value. Other keywords, such as `pattern`, document the value and are not
checked yet. Inputs and outputs are checked against their schemas.

A parameter whose value JSON cannot hold directly names its encoding with
`x-encoding`, at any depth of its schema (under `items` or
`additionalProperties` too). Standard encodings, which every runner knows:

| Encoding | The vector holds | The operation gets |
| --- | --- | --- |
| `utf-8` | text | its UTF-8 bytes |
| `json-text` | JSON text, with `NaN`, `Infinity` and `-Infinity` as tokens | the value; integers of any size stay integers, other numbers are doubles |

A `null` value is passed as null, not decoded. An item may define its own
encoding, named `ITEM.NAME` and described in its SPEC.md (`blocks.steps`).
Every runner in every language must implement each one, so keep them few:
an item defines one only when its operation takes something JSON cannot be
decoded into by the standard ones, such as a function.

## Rules: the contract, one sentence each

Each rule has a stable `id`, `ITEM.NAME`, and one sentence of `text`. SPEC.md
says the same in prose, with the reasons; the rules are what the cases pin. A
rule's id never changes meaning: a rule that changes gets a new id.

## Cases: evidence

Each case has a unique `name`, its `operation`, the `rules` it pins, its
`input` by parameter name, and either `output` (the result) or `error` (the
code it refuses with). Outputs compare as JSON, so `1` and `1.0`, `1` and
`true`, or `null` and a missing value differ.

## Checks

A file is well formed when:

- every case's operation is declared, its input names exactly the
  operation's parameters, and each value has the type its schema names;
- every case's rules exist, and every rule is pinned by at least one case;
- an `error` is one its operation lists;
- rule ids start with the item's name, and rule ids and case names are unique;
- every `x-encoding` is a standard one or the item's own.

pubbase's runner is `tests/steps/test_vectors.py`. It moves to pubtest once a
second package has vectors.

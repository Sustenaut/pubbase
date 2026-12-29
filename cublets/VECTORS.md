# Vectors, format 2

A cublet whose behaviour is a function of its input pins it down in
`cublets/NAME/vectors.json`. The file is plain data, so any language and any
delivery (a native module, a crate, a WebAssembly component) runs the same
cases through one generic runner. (Format 2 renamed format 1's `item` key to `cublet`; nothing else changed.) It holds three things, kept apart:

```json
{
  "format": 2,
  "cublet": "env",
  "operations": {"env_name": {"parameters": {"name": {"type": "string"}}, "result": {"type": "string"}}},
  "rules": [{"id": "env.hyphens", "text": "Each `-` becomes `_`."}],
  "cases": [{"name": "a hyphenated name", "operation": "env_name", "rules": ["env.hyphens"],
             "input": {"name": "github-token"}, "output": "GITHUB_TOKEN"}]
}
```

## Operations: the interface

Each key is an operation the cublet offers, named as the cublet's code names it.

- `parameters`: each parameter by name, in the order the operation takes them,
  as a JSON Schema. A case gives every parameter, by name.
- `result`: the result as a JSON Schema.
- `errors`: the error codes (cublet `errors`) the operation may refuse with.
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

A `null` value is passed as null, not decoded. A cublet may define its own
encoding, named `CUBLET.NAME` and described in its SPEC.md (`blocks.steps`).
Every runner in every language must implement each one, so keep them few:
a cublet defines one only when its operation takes something JSON cannot be
decoded into by the standard ones, such as a function.

## Rules: the contract, one sentence each

Each rule has a stable `id`, `CUBLET.NAME`, and one sentence of `text`. SPEC.md
says the same in prose, with the reasons; the rules are what the cases pin. A
rule's id never changes meaning: a rule that changes gets a new id. A sentence
that contradicts its own cases is corrected under the same id.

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
- rule ids start with the cublet's name, and rule ids and case names are unique;
- every `x-encoding` is a standard one or the cublet's own.

pubbase's runner is `tests/steps/test_vectors.py`. It moves to pubtest once a
second package has vectors.

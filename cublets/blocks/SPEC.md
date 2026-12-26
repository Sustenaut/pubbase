# blocks

A versioned configuration block, read at the newest version its reader knows.

`version_of(block)` is the block's `"version"`, or 1 when it names none.

`upgrade(block, steps)` takes the reader's steps table, one step per old
version. Each step turns a block of that version into a later one. The steps
run in turn on a copy of the block, and `block` itself is never changed. The
chain stops, and `upgrade` returns what it has, when:

- the block is not an object (it comes back as it is);
- its version is not an integer: `true`, `false`, `"1"`, `1.0` and `null`
  are not, and nor is a number written with a fraction or exponent;
- its version has no step;
- a step's output is not an object, or its version is not an integer above
  the version the step took. That includes an output naming no version,
  which reads as 1. So a faulty step cannot loop.

Returning the block as it is leaves it to the reader's own check to say what
is wrong. `upgrade` never refuses.

`upgraded(config, name, steps)` is `config` with its object under `name`
upgraded and every other key as it was. A config that is not an object, or
has no object under `name`, comes back as it is.

## The vectors' steps

vectors.json states these rules one sentence each, with ids, and its cases
pin every one (format 2, [VECTORS.md](../VECTORS.md)). `upgrade` lists `block`
as unchanged, so the runner checks it after every case.

A steps table holds functions, so the vectors give it as data in this cublet's
own encoding, `blocks.steps`, which every runner decodes the same way:

- `steps` is an object whose keys are versions written as text, because JSON
  keys are text. Each becomes an integer.
- A step `{"replace": V}` returns `V` as it is.
- Any other step copies the block without the keys listed in `drop`, then
  sets each key of `set` over it.

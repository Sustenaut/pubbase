# env

`env_name(name)` is the environment variable a name (a secret's, a need's) is
exported under, as `./with-secrets` exports it and the tools that read it
name it.

- Every character is upper-cased with the language's full Unicode upper-case
  mapping, which can lengthen the text (`ß` becomes `SS`).
- Then each `-` becomes `_`.
- Every other character stays as it is, so `a.b` gives `A.B`: a name no shell
  can export. Refusing such names is a candidate for 1.0, and would change this
  cublet's behaviour id.
- The empty name gives the empty name.

vectors.json states these rules one sentence each, with ids, and its cases
pin every one (format 2, [VECTORS.md](../VECTORS.md)).

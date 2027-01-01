# ids

The ids of a cublet, worked out from its parts. Every package's cublets are
counted by these rules (format 3 of `cublets.json`): pubbase counts its own with
this cublet, and pubdep counts every other package's with it. An id is lower-case
hex sha256. The design is operating-plane/composable-publets in the business
plan's project files.

- `digest(tag, parts)`: sha256 over the tag's UTF-8 bytes and then each part,
  every one of them, the tag included, preceded by its length as 8 bytes,
  big-endian. The length prefix keeps part boundaries: `ab|c` and `a|bc`
  differ.
- Tags name what is hashed and no package: `cublet-source/3`,
  `cublet-implementation/3`, `cublet-interface/3`, `cublet-behaviour/3`,
  `cublet-contract/3`. Changing a tag changes every id in the fleet.
- `files_id(tag, files)`: for each file in path order, its path (UTF-8) and its
  bytes as read, as parts. No files: no id (`None`/null).
- `source_id(files)`: the cublet's own source files (tag `cublet-source/3`).
  This and the next two are operations in the vectors, so the tag each fixes
  is pinned: the tags are the fleet-wide contract.
- `behaviour_id(tests)`: its vectors and scenario files (tag
  `cublet-behaviour/3`). A change here is an output change.
- `contract_id(spec)`: its SPEC.md (tag `cublet-contract/3`), or no id when it
  has none. A SPEC edit with tests unchanged is not an output change.
- `implementation_id(source, uses, third_party)`: tag
  `cublet-implementation/3`; parts: the source id; `uses`; the number of cublets
  used; for each in name order, its name and implementation id;
  `third-party`; the number of packages; for each in name order, its name and
  locked version. So a change in anything under the cublet changes its
  implementation id, and a name counted under `uses` is never the same as
  one under `third-party`.
- `interface_id(surface)`: tag `cublet-interface/3`; one part, the surface's
  text by cublet `canonical`.

## A Python module's surface

`python_surface(text)` reads a module's source text (never imports it) and
returns `{"names": {NAME: ENTRY}}`:

- The names are those `__all__` lists, when the module assigns `__all__` a
  list or tuple of names written out; otherwise each name defined at the top
  level that does not start with `_`. Imports count only when `__all__` lists
  them.
- A function: `{"kind": "function", "async", "decorators", "parameters",
  "returns"}`. Each parameter has `name`, `kind` (`positional-only`,
  `positional`, `variadic-positional`, `keyword-only`, `variadic-keyword`),
  `annotation` and `default` (whether it has one, not what it is).
- A class: `{"kind": "class", "bases", "decorators", "fields", "members"}`. Bases
  include keywords as `metaclass=M`. Members are defined the same way as a
  module's names, limited to those not starting with `_` and to dunder names
  (`__init__`), nested classes included.
- A class's `fields` are what a decorator or a base may make arguments of, as
  `@dataclass`, `NamedTuple` and pydantic's `BaseModel` do. Each annotated name
  has `name`, `annotation`, `default` and `argument`, in the order the names are
  first written, which is the order a call gives them in. So a new field without a
  default, and two fields that trade places, can be told from a harmless one.
  - A class with neither a base nor a decorator has none (`[]`).
  - A private name counts only where there is a decorator: `@dataclass` makes
    an argument of `_x` too. A `ClassVar` never counts.
  - `default` is `true`, `false`, or `null` where a call doesn't say; never
    what the default is. Nothing and `...` are `false`; any other value but a
    call is `true`. A call given `default`, `default_factory` or `factory`,
    other than `...`, is `true`; one given `...` there or as its first argument
    is `false`; any other is `null`. `x: Box = Box()` has a default and
    `x: int = field(repr=False)` has none, and both read as `null`. So whoever
    compares two surfaces takes `null` for a default that may have come or gone.
  - `argument` holds what such a call says of the argument itself: `alias`,
    `init`, `kw_only` and `validation_alias`, each as it is written, where the
    call gives it. Mostly it is `{}`.
- A value: `{"kind": "value", "annotation"}`, for a name assigned with or
  without an annotation.
- An imported name that `__all__` lists: `{"kind": "imported", "from"}`,
  the module path and name as written, relative dots kept (`.mod.thing`).
- Annotations, decorators and bases are written as Python's `ast.unparse`
  writes them. So `Optional[X]` changed to `X | None` reads as a change of
  surface, which a person can then wave through as a class 4 that isn't.
- Names defined inside top-level `if`, `try` (with its handlers, `else` and
  `finally`) and `with` blocks count as if written at that level, so
  `if TYPE_CHECKING:` and `try: import tomllib` names are seen; the same holds
  in a class body. Each name of a tuple assignment (`A, B = ...`) counts.
- A later definition replaces an earlier one, as at run time. Docstrings,
  bodies and default values are not part of the surface: a changed default
  that changes outputs shows in the behaviour id.
- Not Python, an `__all__` that is not written out (or is added to with
  `+=`), or one naming something the module does not define: `NotPython` (code `not-python`, cublet `errors`).

vectors.json states these rules one sentence each, with ids, and its cases
pin every one (format 2, [VECTORS.md](../VECTORS.md)), with digests that any sha256 can check by hand.

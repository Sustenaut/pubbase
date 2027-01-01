"""A cublet's ids, worked out from its parts: the hash rules every language's
cublet tooling follows, and the public surface of a Python module.

pubbase counts its own cublets with this module, and pubdep counts every other
package's with it, so the two can never disagree on an id.

Cublet `ids`; its contract is cublets/ids/SPEC.md.
"""

from __future__ import annotations

import ast
import hashlib
import re
from typing import Any

from pubbase.canonical import canonical
from pubbase.errors import NotPython

SOURCE = "cublet-source/3"
IMPLEMENTATION = "cublet-implementation/3"
INTERFACE = "cublet-interface/3"
BEHAVIOUR = "cublet-behaviour/3"
CONTRACT = "cublet-contract/3"


def digest(tag: str, parts: list[bytes]) -> str:
    """sha256, as lower-case hex, over `tag` and then each part, every one of
    them preceded by its length as 8 bytes, big-endian."""
    hashed = hashlib.sha256()
    for part in [tag.encode(), *parts]:
        hashed.update(len(part).to_bytes(8, "big"))
        hashed.update(part)
    return hashed.hexdigest()


def files_id(tag: str, files: dict[str, bytes]) -> str | None:
    """The id of a set of files: each path and its bytes, in path order.
    None when there are no files."""
    if not files:
        return None
    parts: list[bytes] = []
    for path in sorted(files):
        parts += [path.encode(), files[path]]
    return digest(tag, parts)


def source_id(files: dict[str, bytes]) -> str | None:
    """The cublet's own code: its source files, and nothing it uses."""
    return files_id(SOURCE, files)


def behaviour_id(tests: dict[str, bytes]) -> str | None:
    """What the cublet does: its vectors and scenarios."""
    return files_id(BEHAVIOUR, tests)


def contract_id(spec: bytes | None) -> str | None:
    """What the cublet promises in words: its SPEC.md. None when it has none."""
    return None if spec is None else digest(CONTRACT, [spec])


def implementation_id(source: str, uses: dict[str, str], third_party: dict[str, str]) -> str:
    """The cublet's code and everything under it: its source id, then each cublet
    it uses with that cublet's implementation id, then each third-party package
    with the version it is locked at, both in name order."""
    parts = [source.encode(), b"uses", str(len(uses)).encode()]
    for name in sorted(uses):
        parts += [name.encode(), uses[name].encode()]
    parts += [b"third-party", str(len(third_party)).encode()]
    for name in sorted(third_party):
        parts += [name.encode(), third_party[name].encode()]
    return digest(IMPLEMENTATION, parts)


def interface_id(surface: Any) -> str:
    """The id of a public surface: its canonical JSON text."""
    return digest(INTERFACE, [canonical(surface).encode()])


# The Python surface.

_KINDS = (("posonlyargs", "positional-only"), ("args", "positional"))


def _text(node: ast.AST | None) -> str | None:
    return None if node is None else ast.unparse(node)


def _public(name: str) -> bool:
    return not name.startswith("_") or (name.startswith("__") and name.endswith("__") and len(name) > 4)


def _parameters(arguments: ast.arguments) -> list[dict[str, Any]]:
    out = []
    positional = [(arg, kind) for field, kind in _KINDS for arg in getattr(arguments, field)]
    defaults = [False] * (len(positional) - len(arguments.defaults)) + [True] * len(arguments.defaults)
    for (arg, kind), default in zip(positional, defaults, strict=True):
        out.append({"name": arg.arg, "kind": kind, "annotation": _text(arg.annotation), "default": default})
    if arguments.vararg:
        out.append({"name": arguments.vararg.arg, "kind": "variadic-positional",
                    "annotation": _text(arguments.vararg.annotation), "default": False})
    for arg, default in zip(arguments.kwonlyargs, arguments.kw_defaults, strict=True):
        out.append({"name": arg.arg, "kind": "keyword-only", "annotation": _text(arg.annotation),
                    "default": default is not None})
    if arguments.kwarg:
        out.append({"name": arguments.kwarg.arg, "kind": "variadic-keyword",
                    "annotation": _text(arguments.kwarg.annotation), "default": False})
    return out


def _function(node: ast.FunctionDef | ast.AsyncFunctionDef) -> dict[str, Any]:
    return {"kind": "function", "async": isinstance(node, ast.AsyncFunctionDef),
            "decorators": [ast.unparse(d) for d in node.decorator_list],
            "parameters": _parameters(node.args), "returns": _text(node.returns)}


_GIVES = {"default", "default_factory", "factory"}
_ARGUMENT = {"alias", "init", "kw_only", "validation_alias"}  # what makes a field another argument, or none
_CLASS_VAR = re.compile(r"""['"]?(\w+\.)*ClassVar\b""")


def _required(value: ast.expr) -> bool:
    """`...`, which pydantic and stubs write for a field that has no default."""
    return isinstance(value, ast.Constant) and value.value is ...


def _stands(value: ast.expr | None) -> bool | None:
    """Whether what a field is assigned is a default. None for a call that
    doesn't say: `Box()` is one, `field(repr=False)` is none, and both are calls."""
    if not isinstance(value, ast.Call):
        return value is not None and not _required(value)
    given = [k.value for k in value.keywords if k.arg in _GIVES]
    if any(not _required(one) for one in given):
        return True
    return False if any(map(_required, given + value.args[:1])) else None


def _fields(node: ast.ClassDef) -> list[dict[str, Any]]:
    """What a base or a decorator may make arguments of: the annotated names, in
    the order they are first written. A decorator sees the private ones too."""
    out: dict[str, dict[str, Any]] = {}
    for entry in _flat(node.body) if node.decorator_list or node.bases or node.keywords else []:
        if (isinstance(entry, ast.AnnAssign) and isinstance(entry.target, ast.Name)
                and (node.decorator_list or _public(entry.target.id))
                and not _CLASS_VAR.match(ast.unparse(entry.annotation))):
            keywords = entry.value.keywords if isinstance(entry.value, ast.Call) else []
            out[entry.target.id] = {"name": entry.target.id, "annotation": _text(entry.annotation),
                                    "default": _stands(entry.value),
                                    "argument": {k.arg: ast.unparse(k.value) for k in keywords if k.arg in _ARGUMENT}}
    return list(out.values())


def _class(node: ast.ClassDef) -> dict[str, Any]:
    bases = [ast.unparse(b) for b in node.bases] + [f"{k.arg}={ast.unparse(k.value)}" for k in node.keywords]
    members = {name: entry for name, entry in _definitions(node.body).items() if _public(name)}
    return {"kind": "class", "bases": bases, "decorators": [ast.unparse(d) for d in node.decorator_list],
            "fields": _fields(node), "members": members}


def _flat(body: list[ast.stmt]) -> list[ast.stmt]:
    """The statements, with the bodies of `if`, `try` and `with` blocks taken in
    order as if written at the same level (`if TYPE_CHECKING:`, `try: import
    tomllib`), so the names they define count."""
    out: list[ast.stmt] = []
    for node in body:
        if isinstance(node, ast.If):
            out += _flat(node.body) + _flat(node.orelse)
        elif isinstance(node, (ast.Try, ast.TryStar)):
            out += _flat(node.body)
            for handler in node.handlers:
                out += _flat(handler.body)
            out += _flat(node.orelse) + _flat(node.finalbody)
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            out += _flat(node.body)
        else:
            out.append(node)
    return out


def _targets(target: ast.expr) -> list[str]:
    """The names an assignment target binds: `a`, and each name in `a, b = ...`."""
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, (ast.Tuple, ast.List)):
        return [name for element in target.elts for name in _targets(element)]
    return []


def _definitions(body: list[ast.stmt]) -> dict[str, dict[str, Any]]:
    """Each name the statements define, later definitions replacing earlier ones."""
    out: dict[str, dict[str, Any]] = {}
    for node in _flat(body):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out[node.name] = _function(node)
        elif isinstance(node, ast.ClassDef):
            out[node.name] = _class(node)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            out[node.target.id] = {"kind": "value", "annotation": _text(node.annotation)}
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                for name in _targets(target):
                    out[name] = {"kind": "value", "annotation": None}
    return out


def _imports(body: list[ast.stmt]) -> dict[str, dict[str, Any]]:
    """Each name the statements import, and where from."""
    out: dict[str, dict[str, Any]] = {}
    for node in _flat(body):
        if isinstance(node, ast.ImportFrom) and node.module != "__future__":
            base = "." * node.level + (node.module or "")
            for alias in node.names:
                origin = base + ("." if node.module else "") + alias.name
                out[alias.asname or alias.name] = {"kind": "imported", "from": origin}
        elif isinstance(node, ast.Import):
            for alias in node.names:
                out[alias.asname or alias.name.split(".")[0]] = {"kind": "imported", "from": alias.name}
    return out


def _exported(body: list[ast.stmt]) -> list[str] | None:
    """The names `__all__` lists, or None when the module has no `__all__`."""
    found = None
    for node in _flat(body):
        if isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) and node.target.id == "__all__":
            raise NotPython("__all__ must be a list or tuple of names written out, not added to")
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, ast.AnnAssign):
            targets = [node.target]
        else:
            continue
        if any(isinstance(t, ast.Name) and t.id == "__all__" for t in targets):
            value = node.value
            if not (isinstance(value, (ast.List, ast.Tuple))
                    and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in value.elts)):
                raise NotPython("__all__ must be a list or tuple of names written out")
            found = [e.value for e in value.elts]
    return found


def python_surface(text: str) -> dict[str, Any]:
    """The public surface of a Python module's source text: each public name,
    what kind of thing it is, and its signature. Docstrings, bodies and
    what a default is are not part of it."""
    try:
        tree = ast.parse(text)
    except SyntaxError as error:
        raise NotPython(f"not Python: {error.msg} (line {error.lineno})") from error
    defined, imported = _definitions(tree.body), _imports(tree.body)
    exported = _exported(tree.body)
    if exported is None:
        return {"names": {name: entry for name, entry in defined.items() if not name.startswith("_")}}
    names = {}
    for name in exported:
        if name in defined:
            names[name] = defined[name]
        elif name in imported:
            names[name] = imported[name]
        else:
            raise NotPython(f"__all__ names {name}, which the module does not define")
    names.pop("__all__", None)
    return {"names": names}

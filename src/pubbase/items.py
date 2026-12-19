"""Each item's ids, as written to items.json (format 2), and the check that the
file is current.

An item is one module of pubbase, with a contract (`items/NAME/SPEC.md`), tests
that pin it down (data vectors in `items/NAME/vectors.json`, or scenarios in
`tests/features/NAME.feature`), and a tier (`items/NAME/item.json`). Its ids
follow item `ids`, the rules every package's items are counted by:

- source: its module's text;
- implementation: its source id and, in name order, the implementation ids of
  the items it uses, so a change deep inside reaches every item above it;
- interface: its public surface (names and signatures);
- behaviour: its tests;
- contract: its SPEC.md.

items.json is pubbase's record of them, written by `python -m pubbase items
--write` from the source tree and shipped in the wheel. `--check` fails when it
is out of date, when an item's `uses` differ from the pubbase modules its module
imports, when an item imports anything outside the standard library, or when
an item uses one of a higher tier.

This module is not an item: it is how pubbase counts its own.
"""

from __future__ import annotations

import ast
import json
import sys
from importlib import resources
from pathlib import Path
from typing import Any

from pubbase import ids

FORMAT = 2
RECORD = "src/pubbase/items.json"
# pubbase is tier 0 and uses the standard library only, so no third-party
# package is allowed to it, primitive or not.
PACKAGE = {"name": "pubbase", "ecosystem": "pypi", "tier0_primitives": []}
TIERS = range(5)


def declared(root: Path) -> dict[str, dict[str, Any]]:
    """The items the source tree declares: items/NAME/item.json for each NAME."""
    out = {}
    for path in sorted((root / "items").glob("*/item.json")):
        out[path.parent.name] = json.loads(path.read_text(encoding="utf-8"))
    return out


def _module(root: Path, name: str) -> Path:
    return root / "src" / "pubbase" / f"{name}.py"


def imports(root: Path, name: str) -> tuple[list[str], list[str]]:
    """The pubbase modules item `name`'s module imports, and the top-level
    modules it imports from outside pubbase and the standard library, each
    in name order."""
    tree = ast.parse(_module(root, name).read_text(encoding="utf-8"))
    ours, other = set(), set()
    modules = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and not node.level:
            modules.append(node.module)
        elif isinstance(node, ast.Import):
            modules += [alias.name for alias in node.names]
    for module in modules:
        top = module.split(".")[0]
        if top == "pubbase":
            ours.add(module.split(".")[1])
        elif top not in sys.stdlib_module_names and top != "__future__":
            other.add(top)
    return sorted(ours), sorted(other)


def computed(root: Path) -> dict[str, Any]:
    """items.json's content, worked out from the source tree at `root`."""
    items = declared(root)
    done: dict[str, str] = {}

    def implementation(name: str, seen: tuple[str, ...] = ()) -> str:
        if name in seen:
            raise ValueError(f"items use each other in a cycle: {' -> '.join([*seen, name])}")
        if name not in done:
            source = ids.source_id({f"src/pubbase/{name}.py": _module(root, name).read_bytes()})
            uses = {used: implementation(used, (*seen, name)) for used in items[name].get("uses", [])}
            done[name] = ids.implementation_id(source, uses, {})
        return done[name]

    out = {}
    for name, item in items.items():
        tests = sorted(item["tests"])
        spec = root / "items" / name / "SPEC.md"
        module = _module(root, name)
        out[name] = {
            "tier": item["tier"],
            "uses": sorted(item.get("uses", [])),
            "third_party": [],
            "tests": tests,
            "source": ids.source_id({f"src/pubbase/{name}.py": module.read_bytes()}),
            "implementation": implementation(name),
            "interface": ids.interface_id(ids.python_surface(module.read_text(encoding="utf-8"))),
            "behaviour": ids.behaviour_id({path: (root / path).read_bytes() for path in tests}),
            "contract": ids.contract_id(spec.read_bytes() if spec.is_file() else None),
        }
    return {"format": FORMAT, "package": PACKAGE, "items": out}


def problems(root: Path) -> list[str]:
    """What is wrong with the source tree's items: one line each."""
    found = []
    items = declared(root)
    for name, item in items.items():
        if not _module(root, name).is_file():
            found.append(f"item {name} has no module src/pubbase/{name}.py")
            continue
        if item.get("tier") not in TIERS or isinstance(item.get("tier"), bool):
            found.append(f"item {name} has no tier: give items/{name}/item.json a \"tier\" from 0 to 4")
            continue
        used = sorted(item.get("uses", []))
        imported, other = imports(root, name)
        if used != imported:
            found.append(f"item {name} uses {used or 'nothing'} but its module imports {imported or 'nothing'}")
        for package in other:
            if item["tier"] > 0 or package not in PACKAGE["tier0_primitives"]:
                found.append(f"item {name} imports {package}, which is not in the standard library")
        for dependency in used:
            if dependency not in items:
                found.append(f"item {name} uses {dependency}, which is not an item")
            elif items[dependency].get("tier", 0) > item["tier"]:
                found.append(f"item {name} (tier {item['tier']}) uses {dependency}, "
                             f"which is tier {items[dependency]['tier']}")
    if found:
        return found
    record = root / RECORD
    wanted = json.dumps(computed(root), indent=2, sort_keys=True) + "\n"
    if not record.is_file() or record.read_text(encoding="utf-8") != wanted:
        found.append(f"{RECORD} is out of date: run `python -m pubbase items --write`")
    return found


def write(root: Path) -> None:
    """Write items.json from the source tree at `root`."""
    (root / RECORD).write_text(json.dumps(computed(root), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def shipped() -> dict[str, Any]:
    """The items.json this installed pubbase was built with."""
    return json.loads(resources.files("pubbase").joinpath("items.json").read_text(encoding="utf-8"))

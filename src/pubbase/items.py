"""Each item's ids, as written to items.json, and the check that the file is current.

An item is one module of pubbase, with a contract (`items/NAME/SPEC.md`) and
tests that pin it down: data vectors (`items/NAME/vectors.json`) where the
behaviour is a function of its input, or scenarios (`tests/features/NAME.feature`)
where it touches the system. Each item has two ids:

- implementation: sha256 over its module's text and, in name order, the
  implementation ids of the items it uses (its `uses`), so a change deep
  inside reaches every item above it;
- behaviour: sha256 over its contract and its tests.

items.json is pubbase's record of both, written by `python -m pubbase items
--write` from the source tree and shipped in the wheel. `--check` fails when it
is out of date, or when an item's `uses` differ from the pubbase modules its
module imports.

This module is not an item: it is how items are counted.
"""

from __future__ import annotations

import ast
import hashlib
import json
from importlib import resources
from pathlib import Path
from typing import Any

FORMAT = 1
RECORD = "src/pubbase/items.json"


def _sha256(parts: list[bytes]) -> str:
    digest = hashlib.sha256()
    for part in parts:
        digest.update(len(part).to_bytes(8, "big"))
        digest.update(part)
    return digest.hexdigest()


def declared(root: Path) -> dict[str, dict[str, Any]]:
    """The items the source tree declares: items/NAME/item.json for each NAME."""
    out = {}
    for path in sorted((root / "items").glob("*/item.json")):
        out[path.parent.name] = json.loads(path.read_text(encoding="utf-8"))
    return out


def imports(root: Path, name: str) -> list[str]:
    """The pubbase modules item `name`'s module imports, in name order."""
    tree = ast.parse((root / "src" / "pubbase" / f"{name}.py").read_text(encoding="utf-8"))
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("pubbase."):
            found.add(node.module.split(".")[1])
        elif isinstance(node, ast.Import):
            found.update(a.name.split(".")[1] for a in node.names if a.name.startswith("pubbase."))
    return sorted(found)


def computed(root: Path) -> dict[str, Any]:
    """items.json's content, worked out from the source tree at `root`."""
    items = declared(root)
    ids: dict[str, dict[str, str]] = {}

    def implementation(name: str, seen: tuple[str, ...] = ()) -> str:
        if name in seen:
            raise ValueError(f"items use each other in a cycle: {' -> '.join([*seen, name])}")
        if name not in ids:
            uses = sorted(items[name].get("uses", []))
            parts = [b"pubbase-item-implementation/1", (root / "src" / "pubbase" / f"{name}.py").read_bytes()]
            for used in uses:
                parts += [used.encode(), implementation(used, (*seen, name)).encode()]
            ids[name] = {"implementation": _sha256(parts)}
        return ids[name]["implementation"]

    out = {}
    for name, item in items.items():
        tests = sorted(item["tests"])
        parts = [b"pubbase-item-behaviour/1"]
        for path in [f"items/{name}/SPEC.md", *tests]:
            parts += [path.encode(), (root / path).read_bytes()]
        out[name] = {
            "uses": sorted(item.get("uses", [])),
            "tests": tests,
            "implementation": implementation(name),
            "behaviour": _sha256(parts),
        }
    return {"format": FORMAT, "items": out}


def problems(root: Path) -> list[str]:
    """What is wrong with the source tree's items: one line each."""
    found = []
    items = declared(root)
    for name, item in items.items():
        if not (root / "src" / "pubbase" / f"{name}.py").is_file():
            found.append(f"item {name} has no module src/pubbase/{name}.py")
            continue
        used, imported = sorted(item.get("uses", [])), imports(root, name)
        if used != imported:
            found.append(f"item {name} uses {used or 'nothing'} but its module imports {imported or 'nothing'}")
        for other in used:
            if other not in items:
                found.append(f"item {name} uses {other}, which is not an item")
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

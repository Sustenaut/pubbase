"""Each cublet's ids, as written to cublets.json (format 3), and the check that the
file is current.

A cublet is one module of pubbase, with a contract (`cublets/NAME/SPEC.md`), tests
that pin it down (data vectors in `cublets/NAME/vectors.json`, or scenarios in
`tests/features/NAME.feature`), and a tier (`cublets/NAME/cublet.json`). Its ids
follow cublet `ids`, the rules every package's cublets are counted by:

- source: its module's text;
- implementation: its source id and, in name order, the implementation ids of
  the cublets it uses, so a change deep inside reaches every cublet above it;
- interface: its public surface (names and signatures);
- behaviour: its tests;
- contract: its SPEC.md.

cublets.json is pubbase's record of them, written by `python -m pubbase cublets
--write` from the source tree and shipped in the wheel. `--check` fails when it
is out of date, when a cublet's `uses` differ from the pubbase modules its module
imports, when a cublet imports anything outside the standard library, or when
a cublet uses one of a higher tier.

This module is not a cublet: it is how pubbase counts its own.
"""

from __future__ import annotations

import ast
import json
import sys
from importlib import resources
from pathlib import Path
from typing import Any

from pubbase import ids

FORMAT = 3
RECORD = "src/pubbase/cublets.json"
# pubbase is tier 0 and uses the standard library only, so no third-party
# package is allowed to it, primitive or not.
PACKAGE = {"name": "pubbase", "ecosystem": "pypi", "tier0_primitives": []}
TIERS = range(5)


def declared(root: Path) -> dict[str, dict[str, Any]]:
    """The cublets the source tree declares: cublets/NAME/cublet.json for each NAME."""
    out = {}
    for path in sorted((root / "cublets").glob("*/cublet.json")):
        out[path.parent.name] = json.loads(path.read_text(encoding="utf-8"))
    return out


def _module(root: Path, name: str) -> Path:
    return root / "src" / "pubbase" / f"{name}.py"


def imports(root: Path, name: str) -> tuple[list[str], list[str]]:
    """The pubbase modules cublet `name`'s module imports, and the top-level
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
    """cublets.json's content, worked out from the source tree at `root`."""
    cublets = declared(root)
    done: dict[str, str] = {}

    def implementation(name: str, seen: tuple[str, ...] = ()) -> str:
        if name in seen:
            raise ValueError(f"cublets use each other in a cycle: {' -> '.join([*seen, name])}")
        if name not in done:
            source = ids.source_id({f"src/pubbase/{name}.py": _module(root, name).read_bytes()})
            uses = {used: implementation(used, (*seen, name)) for used in cublets[name].get("uses", [])}
            done[name] = ids.implementation_id(source, uses, {})
        return done[name]

    out = {}
    for name, cublet in cublets.items():
        tests = sorted(cublet["tests"])
        spec = root / "cublets" / name / "SPEC.md"
        module = _module(root, name)
        out[name] = {
            "tier": cublet["tier"],
            "uses": sorted(cublet.get("uses", [])),
            "third_party": [],
            "tests": tests,
            "source": ids.source_id({f"src/pubbase/{name}.py": module.read_bytes()}),
            "implementation": implementation(name),
            "interface": ids.interface_id(ids.python_surface(module.read_text(encoding="utf-8"))),
            "behaviour": ids.behaviour_id({path: (root / path).read_bytes() for path in tests}),
            "contract": ids.contract_id(spec.read_bytes() if spec.is_file() else None),
        }
    return {"format": FORMAT, "package": PACKAGE, "cublets": out}


def problems(root: Path) -> list[str]:
    """What is wrong with the source tree's cublets: one line each."""
    found = []
    cublets = declared(root)
    for name, cublet in cublets.items():
        if not _module(root, name).is_file():
            found.append(f"cublet {name} has no module src/pubbase/{name}.py")
            continue
        if cublet.get("tier") not in TIERS or isinstance(cublet.get("tier"), bool):
            found.append(f"cublet {name} has no tier: give cublets/{name}/cublet.json a \"tier\" from 0 to 4")
            continue
        used = sorted(cublet.get("uses", []))
        imported, other = imports(root, name)
        if used != imported:
            found.append(f"cublet {name} uses {used or 'nothing'} but its module imports {imported or 'nothing'}")
        for package in other:
            if cublet["tier"] > 0 or package not in PACKAGE["tier0_primitives"]:
                found.append(f"cublet {name} imports {package}, which is not in the standard library")
        for dependency in used:
            if dependency not in cublets:
                found.append(f"cublet {name} uses {dependency}, which is not a cublet")
            elif cublets[dependency].get("tier", 0) > cublet["tier"]:
                found.append(f"cublet {name} (tier {cublet['tier']}) uses {dependency}, "
                             f"which is tier {cublets[dependency]['tier']}")
    if found:
        return found
    record = root / RECORD
    wanted = json.dumps(computed(root), indent=2, sort_keys=True) + "\n"
    if not record.is_file() or record.read_text(encoding="utf-8") != wanted:
        found.append(f"{RECORD} is out of date: run `python -m pubbase cublets --write`")
    return found


def write(root: Path) -> None:
    """Write cublets.json from the source tree at `root`."""
    (root / RECORD).write_text(json.dumps(computed(root), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def shipped() -> dict[str, Any]:
    """The cublets.json this installed pubbase was built with."""
    return json.loads(resources.files("pubbase").joinpath("cublets.json").read_text(encoding="utf-8"))

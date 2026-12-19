"""Steps for vectors.feature: each item's data vectors, through Python's adapter
for it, as the vectors' "adapter" text describes. A failing vector is named in
the result, with what came and what it pins."""

from __future__ import annotations

import copy
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from pubtest.steps import phrase
from pytest_bdd import scenarios, when

from pubbase import Refused, canonical, env_name, ids, upgrade

scenarios("vectors.feature")

ROOT = Path(__file__).resolve().parents[2]


def _canonical(vector: dict[str, Any]) -> str | None:
    value = json.loads(vector["input"])  # Python's reader takes NaN and Infinity as tokens
    try:
        got = {"output": canonical(value)}
    except Refused as error:
        got = {"error": error.code}
    wanted = {k: vector[k] for k in ("output", "error") if k in vector}
    return None if got == wanted else f"{vector['name']}: {got}, not {wanted}"


def _step(step: dict[str, Any]) -> Callable[[dict[str, Any]], Any]:
    def run(block: dict[str, Any]) -> Any:
        if "replace" in step:
            return copy.deepcopy(step["replace"])
        out = {k: v for k, v in block.items() if k not in step.get("drop", [])}
        out.update(copy.deepcopy(step.get("set", {})))
        return out
    return run


def _blocks(vector: dict[str, Any]) -> str | None:
    steps = {int(version): _step(step) for version, step in vector["steps"].items()}
    block = copy.deepcopy(vector["block"])
    got = upgrade(block, steps)
    if block != vector["block"]:
        return f"{vector['name']}: the block was changed"
    # Compared as JSON text, so 1 and 1.0, or 1 and true, are not taken as equal.
    if json.dumps(got, sort_keys=True) != json.dumps(vector["output"], sort_keys=True):
        return f"{vector['name']}: {got!r}, not {vector['output']!r}"
    return None


def _env(vector: dict[str, Any]) -> str | None:
    got = env_name(vector["input"])
    return None if got == vector["output"] else f"{vector['name']}: {got!r}, not {vector['output']!r}"


def _ids(vector: dict[str, Any]) -> str | None:
    try:
        if "digest" in vector:
            got: Any = ids.digest(vector["digest"]["tag"], [p.encode() for p in vector["digest"]["parts"]])
        elif "files" in vector:
            files = {path: text.encode() for path, text in vector["files"]["files"].items()}
            got = ids.files_id(vector["files"]["tag"], files)
        elif "implementation" in vector:
            given = vector["implementation"]
            got = ids.implementation_id(given["source"], given["uses"], given["third_party"])
        elif "interface" in vector:
            got = ids.interface_id(vector["interface"])
        else:
            got = ids.python_surface(vector["surface"])
    except Refused as error:
        return None if vector.get("error") == error.code else f"{vector['name']}: refused {error.code}"
    if "output" not in vector:
        return f"{vector['name']}: {got!r}, not refused {vector['error']}"
    # Compared as JSON text, so null and a missing id, or 1 and true, are not taken as equal.
    if json.dumps(got, sort_keys=True) != json.dumps(vector["output"], sort_keys=True):
        return f"{vector['name']}: {got!r}, not {vector['output']!r}"
    return None


ADAPTERS = {"canonical": _canonical, "blocks": _blocks, "env": _env, "ids": _ids}


@when(phrase('I run the vectors of "{item}"'))
def run_vectors(pubtest_ctx, item):
    def failures() -> list[str]:
        vectors = json.loads((ROOT / "items" / item / "vectors.json").read_text(encoding="utf-8"))
        assert vectors["item"] == item and vectors["vectors"], f"items/{item}/vectors.json pins nothing"
        return [failed for vector in vectors["vectors"] if (failed := ADAPTERS[item](vector))]
    pubtest_ctx.attempt(failures)

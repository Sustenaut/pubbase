"""Steps for vectors.feature: every cublet's vectors (format 2, cublets/VECTORS.md),
run by one generic runner and checked for form. A failing case is named in the
result, with what came and what it pins."""

from __future__ import annotations

import copy
import importlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from pubtest.steps import phrase
from pytest_bdd import scenarios, when

from pubbase import Refused

scenarios("vectors.feature")

ROOT = Path(__file__).resolve().parents[2]


def _blocks_step(step: dict[str, Any]) -> Callable[[dict[str, Any]], Any]:
    def run(block: dict[str, Any]) -> Any:
        if "replace" in step:
            return copy.deepcopy(step["replace"])
        out = {k: v for k, v in block.items() if k not in step.get("drop", [])}
        out.update(copy.deepcopy(step.get("set", {})))
        return out
    return run


# Standard encodings first; a cublet's own are named CUBLET.NAME and described in its SPEC.md.
ENCODINGS: dict[str, Callable[[Any], Any]] = {
    "utf-8": lambda text: text.encode(),
    "json-text": json.loads,  # Python's reader takes NaN and Infinity as tokens, and big integers whole
    "blocks.steps": lambda steps: {int(version): _blocks_step(step) for version, step in steps.items()},
}

TYPES: dict[str, Callable[[Any], bool]] = {
    "string": lambda v: isinstance(v, str),
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "null": lambda v: v is None,
    "boolean": lambda v: isinstance(v, bool),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
}


def _decode(schema: dict[str, Any], value: Any) -> Any:
    if value is None:
        return None
    if "x-encoding" in schema:
        return ENCODINGS[schema["x-encoding"]](value)
    if isinstance(value, list) and "items" in schema:
        return [_decode(schema["items"], v) for v in value]
    if isinstance(value, dict) and isinstance(schema.get("additionalProperties"), dict):
        return {k: _decode(schema["additionalProperties"], v) for k, v in value.items()}
    return value


def _type_problems(schema: dict[str, Any], value: Any, where: str) -> list[str]:
    wanted = schema.get("type")
    if wanted is not None:
        names = [wanted] if isinstance(wanted, str) else wanted
        if not any(TYPES[name](value) for name in names):
            return [f"{where} is not {wanted}"]
    found = []
    if isinstance(value, list) and "items" in schema:
        for n, v in enumerate(value):
            found += _type_problems(schema["items"], v, f"{where}[{n}]")
    if isinstance(value, dict) and isinstance(schema.get("additionalProperties"), dict):
        for k, v in value.items():
            found += _type_problems(schema["additionalProperties"], v, f"{where}.{k}")
    return found


def _encodings(schema: Any) -> list[str]:
    if not isinstance(schema, dict):
        return []
    found = [schema["x-encoding"]] if "x-encoding" in schema else []
    for key in ("items", "additionalProperties"):
        found += _encodings(schema.get(key))
    return found


def _text(value: Any) -> str:
    # Compared as JSON text, so 1 and 1.0, 1 and true, or null and a missing value are not taken as equal.
    return json.dumps(value, sort_keys=True)


def _read(cublet: str) -> dict[str, Any]:
    return json.loads((ROOT / "cublets" / cublet / "vectors.json").read_text(encoding="utf-8"))


def form_problems(cublet: str, vectors: dict[str, Any]) -> list[str]:
    """What makes a cublet's vectors file not well formed (cublets/VECTORS.md, Checks)."""
    found: list[str] = []
    if vectors.get("format") != 2 or vectors.get("cublet") != cublet:
        return [f"not format 2 vectors of {cublet}"]
    operations, rules, cases = vectors["operations"], vectors["rules"], vectors["cases"]
    rule_ids = [rule["id"] for rule in rules]
    for rule_id in rule_ids:
        if not rule_id.startswith(f"{cublet}."):
            found.append(f"rule {rule_id} does not start with {cublet}.")
        if rule_ids.count(rule_id) > 1:
            found.append(f"rule {rule_id} is listed twice")
    for name, operation in operations.items():
        for encoding in _encodings({"items": operation.get("result")}) + [
            e for schema in operation["parameters"].values() for e in _encodings(schema)
        ]:
            if encoding not in ENCODINGS or ("." in encoding and not encoding.startswith(f"{cublet}.")):
                found.append(f"operation {name}: encoding {encoding} is not standard or {cublet}'s own")
    names = [case["name"] for case in cases]
    pinned = set()
    for case in cases:
        where = f"case {case['name']!r}"
        if names.count(case["name"]) > 1:
            found.append(f"{where} is named twice")
        operation = operations.get(case["operation"])
        if operation is None:
            found.append(f"{where}: operation {case['operation']} is not declared")
            continue
        if set(case["input"]) != set(operation["parameters"]):
            found.append(f"{where}: input {sorted(case['input'])}, not {sorted(operation['parameters'])}")
        for param, value in case["input"].items():
            found += _type_problems(operation["parameters"].get(param, {}), value, f"{where}: {param}")
        if ("output" in case) == ("error" in case):
            found.append(f"{where}: needs one of output or error")
        if "output" in case:
            found += _type_problems(operation["result"], case["output"], f"{where}: output")
        if "error" in case and case["error"] not in operation.get("errors", []):
            found.append(f"{where}: error {case['error']} is not one {case['operation']} lists")
        if not case["rules"]:
            found.append(f"{where} pins no rule")
        for rule_id in case["rules"]:
            if rule_id not in rule_ids:
                found.append(f"{where}: rule {rule_id} is not listed")
            pinned.add(rule_id)
    found += [f"rule {rule_id} is pinned by no case" for rule_id in rule_ids if rule_id not in pinned]
    return found


def case_failure(module: Any, operations: dict[str, Any], case: dict[str, Any]) -> str | None:
    """Runs one case through the cublet's code; None when it holds."""
    operation = operations[case["operation"]]
    given = copy.deepcopy(case["input"])
    arguments = {p: _decode(schema, given[p]) for p, schema in operation["parameters"].items()}
    pins = ", ".join(case["rules"])
    try:
        got: dict[str, Any] = {"output": getattr(module, case["operation"])(**arguments)}
    except Refused as error:
        got = {"error": error.code}
    for param in operation.get("unchanged", []):
        if _text(arguments[param]) != _text(case["input"][param]):
            return f"{case['name']} ({pins}): {param} was changed"
    wanted = {k: case[k] for k in ("output", "error") if k in case}
    if _text(got) != _text(wanted):
        return f"{case['name']} ({pins}): {got!r}, not {wanted!r}"
    return None


@when(phrase('I run the vectors of "{cublet}"'))
def run_vectors(pubtest_ctx, cublet):
    def failures() -> list[str]:
        vectors = _read(cublet)
        module = importlib.import_module(f"pubbase.{cublet}")
        return [f for case in vectors["cases"] if (f := case_failure(module, vectors["operations"], case))]
    pubtest_ctx.attempt(failures)


@when(phrase('I check the form of the vectors of "{cublet}"'))
def check_form(pubtest_ctx, cublet):
    pubtest_ctx.attempt(lambda: form_problems(cublet, _read(cublet)))


@when(phrase('I check the form of the vectors of "{cublet}" with {change}'))
def check_changed_form(pubtest_ctx, cublet, change):
    vectors = _read(cublet)
    if change == "a rule no case pins":
        vectors["rules"].append({"id": f"{cublet}.unpinned", "text": "Nothing pins this."})
    elif change == "a case pinning an unlisted rule":
        vectors["cases"][0]["rules"].append(f"{cublet}.unlisted")
    elif change == "a case of an undeclared operation":
        vectors["cases"][0]["operation"] = "undeclared"
    elif change == "a case missing a parameter":
        vectors["cases"][0]["input"].popitem()
    elif change == "a case with an unlisted error":
        vectors["cases"][0].pop("output", None)
        vectors["cases"][0]["error"] = "unlisted"
    elif change == "an output of the wrong type":
        vectors["cases"][0]["output"] = 1
    elif change == "an unknown encoding":
        operation = next(iter(vectors["operations"].values()))
        next(iter(operation["parameters"].values()))["x-encoding"] = "other.thing"
    else:
        raise AssertionError(f"no such change: {change}")
    pubtest_ctx.attempt(lambda: form_problems(cublet, vectors))

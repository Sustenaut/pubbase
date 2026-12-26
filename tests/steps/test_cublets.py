"""Steps for cublets.feature: the repository's cublets, and a scratch copy of them
to change."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from pubtest.steps import phrase
from pytest_bdd import given, scenarios, when

from pubbase import cublets

scenarios("cublets.feature")

ROOT = Path(__file__).resolve().parents[2]
KINDS = ("source", "implementation", "interface", "behaviour", "contract")


@given("a copy of the repository's cublets")
def copy_items(pubtest_ctx, tmp_path):
    pubtest_ctx.copy = tmp_path / "copy"
    for part in ("cublets", "src", "tests/features"):
        shutil.copytree(ROOT / part, pubtest_ctx.copy / part, ignore=shutil.ignore_patterns("__pycache__"))


@given(phrase('"{path}" changes in the copy'))
def change(pubtest_ctx, path):
    target = pubtest_ctx.copy / path
    target.write_text(target.read_text(encoding="utf-8") + "\n", encoding="utf-8")


@given(phrase('the copy\'s cublet "{name}" uses nothing'))
def uses_nothing(pubtest_ctx, name):
    path = pubtest_ctx.copy / "cublets" / name / "cublet.json"
    path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), "uses": []}), encoding="utf-8")


@given(phrase('"{path}" gains the line "{line}" in the copy'))
def gains(pubtest_ctx, path, line):
    target = pubtest_ctx.copy / path
    target.write_text(target.read_text(encoding="utf-8") + line + "\n", encoding="utf-8")


@given(phrase('the copy\'s cublet "{name}" has "{key}" set to {value}'))
def set_key(pubtest_ctx, name, key, value):
    path = pubtest_ctx.copy / "cublets" / name / "cublet.json"
    cublet = json.loads(path.read_text(encoding="utf-8"))
    if value == "nothing":
        cublet.pop(key, None)
    else:
        cublet[key] = json.loads(value)
    path.write_text(json.dumps(cublet), encoding="utf-8")


@when("I check the repository's cublets")
def check_repository(pubtest_ctx):
    pubtest_ctx.attempt(lambda: cublets.problems(ROOT))


@when("I check the copy's cublets")
def check_copy(pubtest_ctx):
    pubtest_ctx.attempt(lambda: cublets.problems(pubtest_ctx.copy))


@when("I compare the copy's ids with the repository's")
def compare(pubtest_ctx):
    def changed() -> str:
        old, new = cublets.computed(ROOT)["cublets"], cublets.computed(pubtest_ctx.copy)["cublets"]
        out = []
        for name in sorted(old):
            moved = [kind for kind in KINDS if old[name][kind] != new[name][kind]]
            out.append(f"{name}: {', '.join(moved) or 'same'}")
        return ", ".join(out)
    pubtest_ctx.attempt(changed)


def _command(pubtest_ctx, args: str) -> int:
    from pubbase.__main__ import main
    return main([*args.split(), "--root", str(pubtest_ctx.copy)])


@given(phrase('the command "{args}" ran on the copy'))
def ran(pubtest_ctx, args):
    assert _command(pubtest_ctx, args) == 0


@when(phrase('I run the command "{args}" on the copy'))
def run_on_copy(pubtest_ctx, args):
    pubtest_ctx.attempt(lambda: _command(pubtest_ctx, args))

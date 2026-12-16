"""Steps for files.feature: json_object on files in a scratch directory."""

from __future__ import annotations

from pubtest.steps import phrase
from pytest_bdd import given, scenarios, then, when

from pubbase import json_object

scenarios("files.feature")


@given(phrase('a file "{path}" holding the bytes "{hexed}"'))
def holds_bytes(pubtest_ctx, path, hexed):
    target = pubtest_ctx.directory / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(bytes.fromhex(hexed))


@when(phrase('I read the JSON object in "{path}"'))
def read_object(pubtest_ctx, path):
    pubtest_ctx.attempt(lambda: json_object(pubtest_ctx.directory / path))


@then(phrase('the refusal\'s code is "{code}"'))
def refusal_code(pubtest_ctx, code):
    refused = pubtest_ctx.outcome.refused
    pubtest_ctx.refusal_read = True
    assert refused is not None, f"it was not refused: {pubtest_ctx.outcome.value!r}"
    assert getattr(refused.error, "code", None) == code, f"the refusal is {refused.error!r}"

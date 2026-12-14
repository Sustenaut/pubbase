"""Steps for blocks.feature, with a one-step table: version 1 becomes 2."""

from __future__ import annotations

import json

from pubtest.steps import phrase
from pytest_bdd import scenarios, when

from pubbase import upgraded, version_of

scenarios("blocks.feature")

STEPS = {1: lambda block: {"version": 2, **{k: v for k, v in block.items() if k != "version"}}}


@when(phrase('I upgrade the "{name}" block of:'))
def upgrade_block(pubtest_ctx, name, docstring):
    pubtest_ctx.attempt(lambda: upgraded(json.loads(docstring), name, STEPS))


@when("I read the version of:")
def read_version(pubtest_ctx, docstring):
    pubtest_ctx.attempt(lambda: version_of(json.loads(docstring)))

"""Steps for errors.feature."""

from __future__ import annotations

from pubtest.steps import phrase
from pytest_bdd import scenarios, when

from pubbase import errors

scenarios("errors.feature")


def _shown(error: errors.Refused) -> dict:
    return {"code": error.code, "message": str(error), "refused": isinstance(error, errors.Refused),
            "value_error": isinstance(error, ValueError)}


@when(phrase('I make the refusal "{kind}"'))
def make(pubtest_ctx, kind):
    made = {"Refused": lambda: errors.Refused("no"), "NotJson": lambda: errors.NotJson("no"),
            "NotPython": lambda: errors.NotPython("no"),
            "Outside": lambda: errors.Outside("p", "the input", ["here"])}[kind]
    pubtest_ctx.attempt(lambda: _shown(made()))


@when(phrase('I make the refusal "Outside" for "{path}" as "{what}", allowed in "{where}"'))
def make_outside(pubtest_ctx, path, what, where):
    pubtest_ctx.attempt(lambda: _shown(errors.Outside(path, what, where.split(","))))

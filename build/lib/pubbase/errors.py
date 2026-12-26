"""The errors pubbase raises. A tool catches them and ends in its own way
(`pubrules: …` and so on): the base never exits, prints or logs.

Cublet `errors`; its contract is cublets/errors/SPEC.md.
"""

from __future__ import annotations


class Refused(ValueError):
    """An input pubbase will not take. `code` names the kind, and stays the same
    in every language; the message is for a person and may change."""

    code = "refused"


class Outside(Refused):
    """A path that lies outside the directories it may be in."""

    code = "outside"

    def __init__(self, path: object, what: str, where: list[str]) -> None:
        self.path, self.what, self.where = path, what, where
        super().__init__(f"{what} ({path}) must be in {' or '.join(where)}")


class NotJson(Refused):
    """A value JSON cannot hold: NaN or an infinity, or a type JSON has no form for;
    or a text that is not JSON."""

    code = "not-json"


class Missing(Refused):
    """A file that is not there (a directory in its place counts as not there)."""

    code = "missing"

    def __init__(self, path: object) -> None:
        self.path = path
        super().__init__(f"no file {path}")


class NotObject(Refused):
    """JSON that is not the object it must be."""

    code = "not-object"

    def __init__(self, path: object, found: str) -> None:
        self.path, self.found = path, found
        super().__init__(f"{path} holds a JSON {found}, not an object")


class NotPython(Refused):
    """Source text whose public surface cannot be read: not Python, or an
    `__all__` that is not a list of names written out, or that names something
    the module does not define."""

    code = "not-python"

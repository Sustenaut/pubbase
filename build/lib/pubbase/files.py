"""A file that holds one JSON object, such as a tool's configuration.

The generic part of each tool's `read_config`: the file is there, it is JSON,
and it is an object. The tool keeps its own file name, its own checks of what
the object says, and its own messages.

Cublet `files`; its contract is cublets/files/SPEC.md.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pubbase.errors import Missing, NotJson, NotObject


def _kind(value: Any) -> str:
    """The JSON name of a decoded value's kind."""
    if isinstance(value, list):
        return "array"
    if isinstance(value, str):
        return "string"
    if isinstance(value, bool):
        return "boolean"
    return "null" if value is None else "number"


def _constant(token: str) -> Any:
    raise ValueError(f"{token} is not JSON")


def json_object(path: Path | str) -> dict[str, Any]:
    """The JSON object the UTF-8 file at `path` holds. Raises `Missing` when there
    is no such file, `NotJson` when its text is not JSON (or not UTF-8, or holds
    NaN or an infinity), and `NotObject` when it holds another JSON value."""
    path = Path(path)
    if not path.is_file():
        raise Missing(path)
    try:
        value = json.loads(path.read_bytes().decode("utf-8"), parse_constant=_constant)
    except (UnicodeDecodeError, ValueError) as error:
        raise NotJson(f"{path} is not JSON: {error}") from None
    if not isinstance(value, dict):
        raise NotObject(path, _kind(value))
    return value

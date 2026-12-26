"""A versioned configuration block, such as one in pubrules.json, read at the
newest version its reader knows.

A block names its shape in `"version"` (1 when it names none). Its reader keeps
one step per old version, each turning a block of that version into the next,
and `upgrade` chains them, so a block written years ago is read as if written
today and the reader's code only knows the newest shape.

Cublet `blocks`; its contract is cublets/blocks/SPEC.md.
"""

from __future__ import annotations

import copy
from collections.abc import Callable, Mapping
from typing import Any

Step = Callable[[dict[str, Any]], dict[str, Any]]


def version_of(block: Mapping[str, Any]) -> Any:
    """A block's version: its `"version"`, or 1 when it names none."""
    return block.get("version", 1)


def upgrade(block: Any, steps: Mapping[int, Step]) -> Any:
    """`block` brought up through `steps`, one step per version, until its version
    has no step. A block that is not an object, or whose version is not an integer
    (`true` and `"1"` are not), comes back as it is, for the reader's check to name.
    The chain also stops at a step's output that is not an object, or whose version
    is not an integer above the one the step took, so a faulty step cannot loop.
    `block` itself is never changed: the steps work on a copy."""
    if not isinstance(block, dict):
        return block
    block = copy.deepcopy(block)
    while True:
        version = _integer(version_of(block))
        if version is None or version not in steps:
            return block
        block = steps[version](block)
        if not isinstance(block, dict):
            return block
        after = _integer(version_of(block))
        if after is None or after <= version:
            return block


def _integer(version: Any) -> int | None:
    """`version` when it is an integer (and not `true` or `false`), else None."""
    return None if isinstance(version, bool) or not isinstance(version, int) else version


def upgraded(config: Any, name: str, steps: Mapping[int, Step]) -> Any:
    """`config` with its block `name` upgraded and every other key as it was. A config
    that is not an object, or has no object under `name`, comes back as it is."""
    if not isinstance(config, dict) or not isinstance(config.get(name), dict):
        return config
    return {**config, name: upgrade(config[name], steps)}

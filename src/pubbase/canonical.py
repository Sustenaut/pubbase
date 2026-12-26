"""One text for a JSON value, however it was spaced or its keys ordered, so two
values can be compared, or hashed, as text.

Cublet `canonical`; its contract is cublets/canonical/SPEC.md.
"""

from __future__ import annotations

import json
from typing import Any

from pubbase.errors import NotJson


def canonical(value: Any) -> str:
    """`value` as JSON with its object keys sorted, no spaces, and text left as
    it is (not escaped to ASCII). Numbers are written as Python's `json.dumps`
    writes them. NaN, an infinity, or a value JSON has no form for raises
    `NotJson`."""
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (ValueError, TypeError) as error:
        raise NotJson(f"not JSON: {error}") from error

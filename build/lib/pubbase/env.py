"""The environment variable a name is exported under, as `./with-secrets` and the
tools that read what it exports name them.

Cublet `env`; its contract is cublets/env/SPEC.md.
"""

from __future__ import annotations


def env_name(name: str) -> str:
    """`name` upper-cased, with each `-` made `_`; every other character as it is."""
    return name.upper().replace("-", "_")

"""Where a path given from outside, such as on a command line, may point.

A tool reads its inputs and writes its reports only inside the working
directory or a temporary directory (the system's, or the Actions runner's
`RUNNER_TEMP`), so a mistyped or malicious argument cannot reach a file
elsewhere.

Cublet `paths`; its contract is cublets/paths/SPEC.md.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from pubbase.errors import Outside


def bases() -> list[Path]:
    """The directories such a path may lie in, resolved: the working directory,
    the temporary directory, and `RUNNER_TEMP` when it is set."""
    out = [Path.cwd(), Path(tempfile.gettempdir())]
    if os.environ.get("RUNNER_TEMP"):
        out.append(Path(os.environ["RUNNER_TEMP"]))
    return [base.resolve() for base in out]


def confined(path: Path | str, what: str, also: tuple[Path | str, ...] = ()) -> Path:
    """`path`, resolved (symbolic links followed), when it lies in one of `bases()`
    or of `also`, each resolved too. Otherwise raises `Outside`, naming `what`."""
    resolved = Path(path).resolve()
    allowed = [*bases(), *(Path(a).resolve() for a in also)]
    if any(resolved.is_relative_to(base) for base in allowed):
        return resolved
    raise Outside(path, what, ["the working directory", "a temporary directory", *(str(a) for a in also)])

"""pubbase's suite, on pubtest's steps (its GRAMMAR.md).

The program it runs is `pubbase`, the one installed beside the Python running
this suite (`make venv`'s), unless PUBBASE_BIN_DIR names another.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

os.environ["PUBBASE_BIN_DIR"] = os.environ.get("PUBBASE_BIN_DIR", str(Path(sys.executable).parent))

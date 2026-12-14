"""`python -m pubbase items`: the ids of this pubbase's items.

    python -m pubbase items             each item and its implementation id
    python -m pubbase items --json      items.json, as this pubbase was built with it
    python -m pubbase items --check     fail when the source tree's items.json is out of date
    python -m pubbase items --write     write the source tree's items.json

--check and --write work on the source tree in the working directory (or --root).
This is pubbase's only command. It stays on bare argparse: pubbase is the bottom
tier, and can import nothing above it, pubcli included.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pubbase import items


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pubbase", allow_abbrev=False,
                                     description="The ids of pubbase's items.")
    commands = parser.add_subparsers(dest="command", required=True)
    shown = commands.add_parser("items", allow_abbrev=False, help="each item's ids")
    mode = shown.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true", help="items.json, as this pubbase was built with it")
    mode.add_argument("--check", action="store_true", help="fail when the source tree's items.json is out of date")
    mode.add_argument("--write", action="store_true", help="write the source tree's items.json")
    shown.add_argument("--root", type=Path, default=Path.cwd(), help="the source tree (default: here)")
    args = parser.parse_args(argv)
    if args.check:
        found = items.problems(args.root)
        for line in found:
            print(f"pubbase: {line}", file=sys.stderr)
        if not found:
            print(f"{len(items.declared(args.root))} items, items.json is current")
        return 1 if found else 0
    if args.write:
        items.write(args.root)
        print(f"wrote {items.RECORD}")
        return 0
    record = items.shipped()
    if args.json:
        print(json.dumps(record, indent=2, sort_keys=True))
    else:
        for name, item in sorted(record["items"].items()):
            print(f"{name}  {item['implementation'][:16]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

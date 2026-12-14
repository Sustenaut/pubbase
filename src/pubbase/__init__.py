"""pubbase: the bottom tier of the pub* tools, the standard library only.

Each module is an item with its own contract, tests and id (items.json):

- `paths.confined`: a path from outside, kept to the working and temporary directories;
- `canonical.canonical`: one text for a JSON value;
- `blocks.upgrade`: a versioned configuration block brought to its newest shape;
- `errors`: what they raise, which a tool turns into its own way of stopping.
"""

from pubbase.blocks import upgrade, upgraded, version_of
from pubbase.canonical import canonical
from pubbase.errors import NotJson, Outside, Refused
from pubbase.paths import bases, confined

__all__ = ["NotJson", "Outside", "Refused", "bases", "canonical", "confined", "upgrade", "upgraded", "version_of"]

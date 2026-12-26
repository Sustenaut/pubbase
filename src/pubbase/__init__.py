"""pubbase: the bottom tier of the pub* tools, the standard library only.

Each module is a cublet with its own contract, tests and id (cublets.json):

- `paths.confined`: a path from outside, kept to the working and temporary directories;
- `canonical.canonical`: one text for a JSON value;
- `blocks.upgrade`: a versioned configuration block brought to its newest shape;
- `files.json_object`: the JSON object a file holds;
- `env.env_name`: the environment variable a name is exported under;
- `ids`: a cublet's ids, and a Python module's public surface;
- `errors`: what they raise, which a tool turns into its own way of stopping.
"""

from pubbase import ids
from pubbase.blocks import upgrade, upgraded, version_of
from pubbase.canonical import canonical
from pubbase.env import env_name
from pubbase.errors import Missing, NotJson, NotObject, NotPython, Outside, Refused
from pubbase.files import json_object
from pubbase.paths import bases, confined

__all__ = ["Missing", "NotJson", "NotObject", "NotPython", "Outside", "Refused", "bases", "canonical", "confined",
           "env_name", "ids", "json_object", "upgrade", "upgraded", "version_of"]

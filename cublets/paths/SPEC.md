# paths

`confined(path, what, also=())` returns `path` resolved, with symbolic links
followed and `..` removed, when it lies in one of the allowed directories.
Otherwise it raises `Outside(path, what, where)` (cublet `errors`).

The allowed directories are `bases()` and `also`, each resolved the same way:

1. the working directory;
2. the system's temporary directory;
3. `RUNNER_TEMP`, when that environment variable is set and not empty.

"Lies in" means the resolved path is the directory itself or below it,
compared by path parts (`/tmpfoo` is not in `/tmp`).

`where`, the places named in the refusal, is "the working directory", "a
temporary directory", then each of `also` as given.

The path need not exist. It is resolved on the system it runs on, so its
behaviour is pinned by scenarios (tests/features/paths.feature), not data.

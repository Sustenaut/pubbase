# errors

What pubbase raises when it will not take an input. The base never exits,
prints or logs: a tool catches these and stops in its own way, with its own
prefix (`pubrules: …`).

- `Refused`: every refusal. Its `code` names the kind, the same in every
  language; its message is for a person and may change.
- `Outside(path, what, where)`, code `outside`: a path outside the
  directories it may be in. It carries the path as given, what the caller
  called it, and the places it may be, and says
  `WHAT (PATH) must be in WHERE`, the places joined with " or ".
- `NotJson`, code `not-json`: a value JSON cannot hold.

In Python each is a `ValueError`, so code that caught the error a tool's own
copy raised keeps working.

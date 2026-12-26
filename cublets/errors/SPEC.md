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
- `NotJson`, code `not-json`: a value JSON cannot hold, or a text that is
  not JSON.
- `Missing(path)`, code `missing`: a file that is not there. It carries the
  path and says `no file PATH`.
- `NotObject(path, found)`, code `not-object`: JSON that is not an object. It
  carries the path and the JSON kind found (`array`, `string`, `number`,
  `boolean` or `null`), and says `PATH holds a JSON KIND, not an object`.
- `NotPython`, code `not-python`: source text whose public surface cannot
  be read (cublet `ids`): not Python, an `__all__` that is not a list or tuple
  of names written out, or one that names something the module does not
  define.

In Python each is a `ValueError`, so code that caught the error a tool's own
copy raised keeps working.

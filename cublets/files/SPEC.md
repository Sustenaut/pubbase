# files

`json_object(path)` reads a file that holds one JSON object, such as a tool's
configuration, and returns the object. It knows no file name and checks
nothing inside the object: the tool that calls it keeps its own name for the
file, its own checks, and its own messages.

- No file at `path` raises `Missing` (code `missing`). A directory in its
  place counts as no file.
- A file that is there but cannot be read (no permission, an I/O error) is
  not refused: the system's own error (`OSError` in Python) goes to the
  caller as it is, since it says something about the machine, not the input.
- The bytes are decoded as UTF-8. Bytes that are not UTF-8 raise `NotJson`
  (code `not-json`). A leading byte order mark is not skipped: the text then
  starts with U+FEFF, which is not JSON, so it raises `NotJson` too.
- Text that is not one JSON value (RFC 8259) raises `NotJson`. That includes
  an empty file, and the tokens `NaN`, `Infinity` and `-Infinity`, which some
  readers take but JSON does not, so an object read here always passes
  `canonical`.
- A JSON value that is not an object raises `NotObject` (code `not-object`),
  naming the kind found.
- An object with the same key twice keeps the last value. This is 0.x's
  contract, the same as every copy it replaces; refusing it is a candidate for
  1.0, and would change this cublet's behaviour id.

The scenarios in tests/features/files.feature pin each of these rules.

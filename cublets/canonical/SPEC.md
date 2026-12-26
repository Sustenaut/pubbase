# canonical

`canonical(value)` writes a JSON value as one text, the same however the
value was spaced or its object keys ordered, so two values compare, or hash,
as text.

- Object keys are sorted by Unicode code point (not by UTF-16 code unit as
  RFC 8785 sorts them, which differs for characters above U+FFFF).
- No whitespace: `,` between cublets and `:` after keys.
- Text is written as it is, not escaped to ASCII and not normalised. Only `"`,
  `\` and the control characters U+0000 to U+001F are escaped: `\"`, `\\`,
  `\b \f \n \r \t`, and `\u00XX` (lower-case hex) for the rest.
- Integers are written in full, of any size.
- Other numbers are IEEE 754 doubles, written as Python's `json.dumps` writes
  them: Python's `repr`, the shortest text that reads back as the same double.
  It uses exponent form from 1e16 up and below 1e-4, with a sign and at least
  two exponent digits (`1e+16`, `1e-07`, `1.5e+300`). A double that is whole
  keeps `.0` (`1.0`, `1000000000000000.0`), and negative zero is `-0.0`.
  This is pubbase 0.1's contract. It is not RFC 8785 (JCS), which writes
  `1e+21` as `1e+21` but `1e20` as `100000000000000000000` and `1e-7` as
  `1e-7`. Whether to move to JCS is decided before a cublet in a second
  language exists, and moving would change this cublet's behaviour id.
- NaN, an infinity, or a value with no JSON form raises `NotJson`
  (code `not-json`, cublet `errors`).

vectors.json states these rules one sentence each, with ids, and its cases
pin every one (format 2, [VECTORS.md](../VECTORS.md)).

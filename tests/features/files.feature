Feature: files: the JSON object a file holds
  json_object(path) reads a UTF-8 file holding one JSON object and returns it;
  a missing file, text that is not JSON, and JSON that is not an object are
  refused, each with its own code (cublets/files/SPEC.md).

  Background:
    Given a scratch directory

  Scenario: A file holding an object gives the object
    Given a file "config.json" holding "{"kind": "service", "n": 2}"
    When I read the JSON object in "config.json"
    Then it is not refused
    And the result is "{"kind": "service", "n": 2}"

  Scenario: Text is read as written, not escaped or normalised
    Given a file "config.json" holding "{"name": "Ööbik ☃"}"
    When I read the JSON object in "config.json"
    Then the result is "{"name": "Ööbik ☃"}"

  Scenario: A missing file is refused as missing
    When I read the JSON object in "absent.json"
    Then the refusal's code is "missing"
    And it is refused, saying "no file"

  Scenario: A directory in the file's place is refused as missing
    Given a file "config.json/inside" holding "{}"
    When I read the JSON object in "config.json"
    Then the refusal's code is "missing"

  Scenario: Text that is not JSON is refused
    Given a file "config.json" holding "{"kind": }"
    When I read the JSON object in "config.json"
    Then the refusal's code is "not-json"

  Scenario: An empty file is refused as not JSON
    Given a file "config.json" holding the bytes ""
    When I read the JSON object in "config.json"
    Then the refusal's code is "not-json"

  Scenario: Bytes that are not UTF-8 are refused as not JSON
    Given a file "config.json" holding the bytes "7b2261223a2022ff227d"
    When I read the JSON object in "config.json"
    Then the refusal's code is "not-json"

  Scenario: A leading byte order mark is refused as not JSON
    Given a file "config.json" holding the bytes "efbbbf7b7d"
    When I read the JSON object in "config.json"
    Then the refusal's code is "not-json"

  Scenario Outline: NaN and the infinities are refused as not JSON
    Given a file "config.json" holding "{"limit": <token>}"
    When I read the JSON object in "config.json"
    Then the refusal's code is "not-json"

    Examples:
      | token     |
      | NaN       |
      | Infinity  |
      | -Infinity |

  Scenario Outline: JSON that is not an object is refused, naming its kind
    Given a file "config.json" holding "<json>"
    When I read the JSON object in "config.json"
    Then the refusal's code is "not-object"
    And it is refused, saying "holds a JSON <kind>, not an object"

    Examples:
      | json   | kind    |
      | [1, 2] | array   |
      | "text" | string  |
      | 3.5    | number  |
      | true   | boolean |
      | null   | null    |

  Scenario: A key given twice keeps its last value
    Given a file "config.json" holding "{"kind": "a", "kind": "b"}"
    When I read the JSON object in "config.json"
    Then the result is "{"kind": "b"}"

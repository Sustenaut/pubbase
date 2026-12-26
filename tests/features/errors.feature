Feature: errors: what pubbase raises, which a tool turns into its own way of stopping
  Each refusal has a code that is the same in every language, and is a
  ValueError, as the copies' errors were (cublets/errors/SPEC.md).

  Scenario Outline: Each refusal names its kind
    When I make the refusal "<kind>"
    Then the result's "code" is "<code>"
    And the result's "refused" is "true"
    And the result's "value_error" is "true"

    Examples:
      | kind      | code       |
      | Refused   | refused    |
      | Outside   | outside    |
      | NotJson   | not-json   |
      | NotPython | not-python |

  Scenario: Outside says what, where and which places
    When I make the refusal "Outside" for "/etc/x" as "the input", allowed in "here,there"
    Then the result's "message" is "the input (/etc/x) must be in here or there"

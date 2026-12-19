Feature: Each item's data vectors hold
  An item whose behaviour is a function of its input pins it down in
  items/NAME/vectors.json, which every language runs through a thin adapter
  (the vectors' "adapter" says how). A vector that fails is named in the result.

  Scenario Outline: Every vector of an item holds
    When I run the vectors of "<item>"
    Then the result is empty

    Examples:
      | item      |
      | canonical |
      | blocks    |
      | env       |
      | ids       |

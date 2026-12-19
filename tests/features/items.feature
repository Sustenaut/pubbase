Feature: Item ids
  Each item has ids by item `ids`: source (its module), implementation (its
  source and the ids of the items it uses), interface (its public surface),
  behaviour (its tests) and contract (its SPEC.md), and a tier. items.json
  (format 2) records them, and the check fails when it is out of date, an
  item's `uses` differ from its imports, it imports outside the standard
  library, or it uses an item of a higher tier.

  Scenario: items.json is current
    When I check the repository's items
    Then the result is empty

  Scenario: A changed module changes its own id and the ids of the items that use it
    Given a copy of the repository's items
    And "src/pubbase/errors.py" changes in the copy
    When I compare the copy's ids with the repository's
    Then the result is "blocks: same, canonical: implementation, env: same, errors: source, implementation, files: implementation, ids: implementation, paths: implementation"

  Scenario: A changed vector changes only the behaviour id
    Given a copy of the repository's items
    And "items/canonical/vectors.json" changes in the copy
    When I compare the copy's ids with the repository's
    Then the result is "blocks: same, canonical: behaviour, env: same, errors: same, files: same, ids: same, paths: same"

  Scenario: A changed SPEC changes only the contract id
    Given a copy of the repository's items
    And "items/env/SPEC.md" changes in the copy
    When I compare the copy's ids with the repository's
    Then the result is "blocks: same, canonical: same, env: contract, errors: same, files: same, ids: same, paths: same"

  Scenario: A new public function changes the interface id too
    Given a copy of the repository's items
    And "src/pubbase/env.py" gains the line "def shout(name: str) -> str: ..." in the copy
    When I compare the copy's ids with the repository's
    Then the result is "blocks: same, canonical: same, env: source, implementation, interface, errors: same, files: same, ids: same, paths: same"

  Scenario: An item without a tier is named
    Given a copy of the repository's items
    And the copy's item "env" has "tier" set to nothing
    When I check the copy's items
    Then the result includes "item env has no tier: give items/env/item.json a \"tier\" from 0 to 4"

  Scenario: An item that uses one of a higher tier is named
    Given a copy of the repository's items
    And the copy's item "errors" has "tier" set to 1
    When I check the copy's items
    Then the result includes "item canonical (tier 0) uses errors, which is tier 1"

  Scenario: An item that imports outside the standard library is named
    Given a copy of the repository's items
    And "src/pubbase/env.py" gains the line "import yaml" in the copy
    When I check the copy's items
    Then the result includes "item env imports yaml, which is not in the standard library"

  Scenario: A copy with a changed module is out of date
    Given a copy of the repository's items
    And "src/pubbase/blocks.py" changes in the copy
    When I check the copy's items
    Then the result includes "src/pubbase/items.json is out of date: run `python -m pubbase items --write`"

  Scenario: An item whose uses differ from its imports is named
    Given a copy of the repository's items
    And the copy's item "canonical" uses nothing
    When I check the copy's items
    Then the result includes "item canonical uses nothing but its module imports ['errors']"

  Scenario: The installed pubbase lists the ids it was built with
    Given the program under test is "pubbase"
    When I run "pubbase items --json"
    Then the exit code is 0
    And the JSON it prints has "format" equal to "2"

  Scenario: The installed pubbase lists each item's implementation id
    Given the program under test is "pubbase"
    When I run "pubbase items"
    Then the exit code is 0
    And it prints a line matching "canonical  *"

  Scenario: The command's check fails on a copy whose module changed
    Given a copy of the repository's items
    And "src/pubbase/paths.py" changes in the copy
    When I run the command "items --check" on the copy
    Then the result is "1"

  Scenario: The command writes items.json, after which the check passes
    Given a copy of the repository's items
    And "src/pubbase/paths.py" changes in the copy
    And the command "items --write" ran on the copy
    When I run the command "items --check" on the copy
    Then the result is "0"

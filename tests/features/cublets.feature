Feature: Cublet ids
  Each cublet has ids by cublet `ids`: source (its module), implementation (its
  source and the ids of the cublets it uses), interface (its public surface),
  behaviour (its tests) and contract (its SPEC.md), and a tier. cublets.json
  (format 3) records them, and the check fails when it is out of date, an
  cublet's `uses` differ from its imports, it imports outside the standard
  library, or it uses a cublet of a higher tier.

  Scenario: cublets.json is current
    When I check the repository's cublets
    Then the result is empty

  Scenario: A changed module changes its own id and the ids of the cublets that use it
    Given a copy of the repository's cublets
    And "src/pubbase/errors.py" changes in the copy
    When I compare the copy's ids with the repository's
    Then the result is "blocks: same, canonical: implementation, env: same, errors: source, implementation, files: implementation, ids: implementation, paths: implementation"

  Scenario: A changed vector changes only the behaviour id
    Given a copy of the repository's cublets
    And "cublets/canonical/vectors.json" changes in the copy
    When I compare the copy's ids with the repository's
    Then the result is "blocks: same, canonical: behaviour, env: same, errors: same, files: same, ids: same, paths: same"

  Scenario: A changed SPEC changes only the contract id
    Given a copy of the repository's cublets
    And "cublets/env/SPEC.md" changes in the copy
    When I compare the copy's ids with the repository's
    Then the result is "blocks: same, canonical: same, env: contract, errors: same, files: same, ids: same, paths: same"

  Scenario: A new public function changes the interface id too
    Given a copy of the repository's cublets
    And "src/pubbase/env.py" gains the line "def shout(name: str) -> str: ..." in the copy
    When I compare the copy's ids with the repository's
    Then the result is "blocks: same, canonical: same, env: source, implementation, interface, errors: same, files: same, ids: same, paths: same"

  Scenario: A cublet without a tier is named
    Given a copy of the repository's cublets
    And the copy's cublet "env" has "tier" set to nothing
    When I check the copy's cublets
    Then the result includes "cublet env has no tier: give cublets/env/cublet.json a \"tier\" from 0 to 4"

  Scenario: A tier of true is no tier
    Given a copy of the repository's cublets
    And the copy's cublet "env" has "tier" set to true
    When I check the copy's cublets
    Then the result includes "cublet env has no tier: give cublets/env/cublet.json a \"tier\" from 0 to 4"

  Scenario: A cublet that uses one of a higher tier is named
    Given a copy of the repository's cublets
    And the copy's cublet "errors" has "tier" set to 1
    When I check the copy's cublets
    Then the result includes "cublet canonical (tier 0) uses errors, which is tier 1"

  Scenario: A cublet that imports outside the standard library is named
    Given a copy of the repository's cublets
    And "src/pubbase/env.py" gains the line "import yaml" in the copy
    When I check the copy's cublets
    Then the result includes "cublet env imports yaml, which is not in the standard library"

  Scenario: Cublets that use each other are refused
    Given a copy of the repository's cublets
    And "src/pubbase/errors.py" gains the line "from pubbase.canonical import encode" in the copy
    And the copy's cublet "errors" has "uses" set to ["canonical"]
    When I check the copy's cublets
    Then it is refused, saying "cublets use each other in a cycle: canonical -> errors -> canonical"

  Scenario: A copy with a changed module is out of date
    Given a copy of the repository's cublets
    And "src/pubbase/blocks.py" changes in the copy
    When I check the copy's cublets
    Then the result includes "src/pubbase/cublets.json is out of date: run `python -m pubbase cublets --write`"

  Scenario: A cublet whose uses differ from its imports is named
    Given a copy of the repository's cublets
    And the copy's cublet "canonical" uses nothing
    When I check the copy's cublets
    Then the result includes "cublet canonical uses nothing but its module imports ['errors']"

  Scenario: The installed pubbase lists the ids it was built with
    Given the program under test is "pubbase"
    When I run "pubbase cublets --json"
    Then the exit code is 0
    And the JSON it prints has "format" equal to "3"

  Scenario: The installed pubbase lists each cublet's implementation id
    Given the program under test is "pubbase"
    When I run "pubbase cublets"
    Then the exit code is 0
    And it prints a line matching "canonical  *"

  Scenario: The command's check fails on a copy whose module changed
    Given a copy of the repository's cublets
    And "src/pubbase/paths.py" changes in the copy
    When I run the command "cublets --check" on the copy
    Then the result is "1"

  Scenario: The command writes cublets.json, after which the check passes
    Given a copy of the repository's cublets
    And "src/pubbase/paths.py" changes in the copy
    And the command "cublets --write" ran on the copy
    When I run the command "cublets --check" on the copy
    Then the result is "0"

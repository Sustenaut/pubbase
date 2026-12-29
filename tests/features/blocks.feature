Feature: blocks: a config file's block upgraded in place of the file
  upgraded(config, name, steps) upgrades one block and leaves every other key
  as it was (cublets/blocks/SPEC.md). upgrade itself is pinned by its vectors.

  Scenario: Only the named block is upgraded
    When I upgrade the "deploy" block of:
      """
      {"kind": "service", "deploy": {"names": ["A"]}, "variables": {"names": []}}
      """
    Then the result is:
      """
      {"kind": "service", "deploy": {"version": 2, "names": ["A"]}, "variables": {"names": []}}
      """

  Scenario: A config without the block comes back as it is
    When I upgrade the "deploy" block of:
      """
      {"kind": "service"}
      """
    Then the result is:
      """
      {"kind": "service"}
      """

  Scenario: A block that is not an object comes back as it is
    When I upgrade the "deploy" block of:
      """
      {"deploy": ["names"]}
      """
    Then the result is:
      """
      {"deploy": ["names"]}
      """

  Scenario: A config that is not an object comes back as it is
    When I upgrade the "deploy" block of:
      """
      ["deploy"]
      """
    Then the result is:
      """
      ["deploy"]
      """

  Scenario: A block naming no version is version 1
    When I read the version of:
      """
      {"names": []}
      """
    Then the result is "1"

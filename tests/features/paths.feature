Feature: paths: a path from outside is kept to the working and temporary directories
  confined(path, what, also) resolves the path, following links, and takes it
  only inside the working directory, the temporary directory, RUNNER_TEMP, or
  a directory in `also` (cublets/paths/SPEC.md). Each scenario works in a scratch
  directory holding "work", the working directory, and "tmp", the temporary
  directory, and names paths from "work".

  Background:
    Given a scratch directory
    And the environment does not set "RUNNER_TEMP"
    And the working directory is "work" in the scratch directory
    And the temporary directory is "tmp" in the scratch directory

  Scenario: A path in the working directory is taken, resolved
    When I confine "reports/../report.json" as "the report"
    Then it is not refused
    And the result is "work/report.json"

  Scenario: The working directory itself is taken
    When I confine "." as "the output"
    Then the result is "work"

  Scenario: A path in the temporary directory is taken
    When I confine "../tmp/run/out.json" as "the report"
    Then the result is "tmp/run/out.json"

  Scenario: A path beside the working directory is refused, naming what it is
    When I confine "../elsewhere/in.json" as "the input"
    Then it is refused, saying "the input (../elsewhere/in.json) must be in the working directory or a temporary directory"

  Scenario: Climbing out with .. is refused
    When I confine "sub/../../elsewhere" as "the input"
    Then it is refused

  Scenario: A directory whose name starts like the temporary one's is not in it
    When I confine "../tmpfoo/out.json" as "the report"
    Then it is refused

  Scenario: A link in the working directory that points out is followed, and refused
    Given a link "work/out" to "elsewhere"
    When I confine "out/in.json" as "the input"
    Then it is refused

  Scenario: The temporary directory counts by where it resolves to
    Given a link "tmplink" to "tmp"
    And the temporary directory is "tmplink" in the scratch directory
    When I confine "../tmp/out.json" as "the report"
    Then the result is "tmp/out.json"

  Scenario: RUNNER_TEMP is allowed when it is set
    Given the environment sets "RUNNER_TEMP" to the scratch directory's "runner"
    When I confine "../runner/out.json" as "the report"
    Then the result is "runner/out.json"

  Scenario: A directory in also is allowed
    When I confine "../elsewhere/in.json" as "the input", also in "../elsewhere"
    Then the result is "elsewhere/in.json"

  Scenario: A directory in also counts by where it resolves to
    Given a link "work/alias" to "elsewhere"
    When I confine "../elsewhere/in.json" as "the input", also in "alias"
    Then the result is "elsewhere/in.json"

  Scenario: The refusal names the directories in also, as given
    When I confine "../other/in.json" as "the input", also in "../elsewhere"
    Then it is refused, saying "the input (../other/in.json) must be in the working directory or a temporary directory or ../elsewhere"

  Scenario: The refusal carries its parts
    When I confine "../other/in.json" as "the input" and keep the refusal
    Then the result's "code" is "outside"
    And the result's "what" is "the input"
    And the result's "path" is "../other/in.json"

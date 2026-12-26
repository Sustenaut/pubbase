Feature: Each cublet's vectors hold
  A cublet whose behaviour is a function of its input pins it down in
  cublets/NAME/vectors.json (format 2, cublets/VECTORS.md): the operations it
  offers, its rules one sentence each, and the cases that pin every rule. One
  generic runner runs every cublet's cases. A case that fails is named in the
  result, with the rules it pins.

  Scenario Outline: Every case of a cublet holds
    When I run the vectors of "<cublet>"
    Then the result is empty

    Examples:
      | cublet      |
      | canonical |
      | blocks    |
      | env       |
      | ids       |

  Scenario Outline: Every cublet's vectors are well formed
    When I check the form of the vectors of "<cublet>"
    Then the result is empty

    Examples:
      | cublet      |
      | canonical |
      | blocks    |
      | env       |
      | ids       |

  Scenario Outline: A vectors file that is not well formed is refused
    When I check the form of the vectors of "env" with <change>
    Then the result includes "<problem>"

    Examples:
      | change                            | problem                                  |
      | a rule no case pins               | rule env.unpinned is pinned by no case |
      | a case pinning an unlisted rule   | case 'a hyphenated name': rule env.unlisted is not listed |
      | a case of an undeclared operation | case 'a hyphenated name': operation undeclared is not declared |
      | a case missing a parameter        | case 'a hyphenated name': input [], not ['name'] |
      | a case with an unlisted error     | case 'a hyphenated name': error unlisted is not one env_name lists |
      | an output of the wrong type       | case 'a hyphenated name': output is not string |
      | an unknown encoding               | operation env_name: encoding other.thing is not standard or env's own |

from story_lint.diagnostics import Severity
from story_lint.parser import parse_text
from story_lint.rules import (
    MAX_BODY_LINES,
    MAX_CRITERIA,
    MAX_STATEMENT_WORDS,
    size_rule,
)

STATEMENT = "En tant que PO, je veux exporter le backlog afin de le partager."
CRITERION = "- Étant donné un backlog, quand j'exporte, alors un fichier est créé."


def run(body: str):
    story = parse_text(f"## US-001 Export\n{body}")[0]
    return list(size_rule(story))


def criteria(count: int) -> str:
    return "\n### Critères d'acceptation\n" + "\n".join([CRITERION] * count) + "\n"


def test_small_story_is_fine():
    assert run(STATEMENT + criteria(3)) == []


def test_limits_are_inclusive():
    statement = " ".join(["mot"] * MAX_STATEMENT_WORDS)
    assert run(statement + criteria(MAX_CRITERIA)) == []


def test_long_statement():
    statement = " ".join(["mot"] * (MAX_STATEMENT_WORDS + 1))
    [d] = run("\n" + statement + "\n")
    assert d.rule == "size"
    assert d.severity is Severity.WARNING
    assert f"{MAX_STATEMENT_WORDS + 1} mots" in d.message
    assert d.line == 3


def test_statement_over_several_lines_is_counted_whole():
    half = " ".join(["mot"] * 30)
    [d] = run(f"{half}\n{half}\n")
    assert "60 mots" in d.message


def test_too_many_criteria_points_to_the_first_one():
    [d] = run(STATEMENT + criteria(MAX_CRITERIA + 1))
    assert d.severity is Severity.WARNING
    assert f"{MAX_CRITERIA + 1} critères" in d.message
    assert d.line == 4


def test_very_long_story_is_an_info():
    notes = "\n### Notes\n" + "\n".join(["Une note."] * MAX_BODY_LINES)
    [d] = run(STATEMENT + notes)
    assert d.severity is Severity.INFO
    assert d.line == 1


def test_blank_lines_do_not_count():
    assert run(STATEMENT + "\n" * (MAX_BODY_LINES * 2)) == []

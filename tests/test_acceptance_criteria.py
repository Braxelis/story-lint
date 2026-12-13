import pytest

from story_lint.diagnostics import Severity
from story_lint.parser import parse_text
from story_lint.rules import acceptance_criteria_rule

STATEMENT = "En tant que PO, je veux exporter le backlog afin de le partager.\n"


def run(body: str):
    story = parse_text(f"## US-001 Titre\n{STATEMENT}{body}")[0]
    return list(acceptance_criteria_rule(story))


@pytest.mark.parametrize(
    "heading",
    [
        "### Critères d'acceptation",
        "### Critères d’acceptation",
        "#### critere d'acceptation",
        "### Critères de acceptation",
    ],
)
def test_section_with_content(heading):
    assert (
        run(f"\n{heading}\n- Étant donné un backlog, quand j'exporte, alors...\n") == []
    )


def test_missing_section_is_an_error():
    [d] = run("\n### Notes\nÀ voir avec l'équipe.\n")
    assert d.rule == "acceptance-criteria"
    assert d.severity is Severity.ERROR
    assert d.line == 1


def test_empty_section_is_a_warning_on_its_heading():
    [d] = run("\n### Critères d'acceptation\n\n### Notes\nTexte.\n")
    assert d.severity is Severity.WARNING
    assert "vide" in d.message
    assert d.line == 4


def test_empty_section_at_end_of_story():
    [d] = run("\n### Critères d'acceptation\n\n")
    assert d.severity is Severity.WARNING


def test_mention_in_text_is_not_a_section():
    [d] = run("Les critères d'acceptation viendront plus tard.\n")
    assert d.severity is Severity.ERROR

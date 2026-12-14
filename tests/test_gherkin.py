import pytest

from story_lint.diagnostics import Severity
from story_lint.parser import parse_text
from story_lint.rules import gherkin_rule

HEAD = (
    "## US-001 Titre\n"
    "En tant que PO, je veux exporter le backlog afin de le partager.\n"
    "\n### Critères d'acceptation\n"
)


def run(criteria: str):
    story = parse_text(HEAD + criteria)[0]
    return list(gherkin_rule(story))


@pytest.mark.parametrize(
    "criteria",
    [
        "- Étant donné un backlog, quand j'exporte, alors un fichier est créé.\n",
        "* étant donnés deux comptes, lorsqu'ils se connectent, alors ils voient...\n",
        "1. Etant donnée une erreur, quand je valide, alors un message s'affiche.\n",
        "Étant donné un backlog\nQuand j'exporte\nAlors un fichier est créé\n",
        "- Étant donné un backlog,\n  quand j'exporte,\n  alors un CSV est créé.\n",
    ],
)
def test_well_formed_criteria(criteria):
    assert run(criteria) == []


def test_each_list_item_is_checked():
    [d] = run(
        "- Étant donné un backlog, quand j'exporte, alors un fichier est créé.\n"
        "- L'export est rapide.\n"
    )
    assert d.rule == "gherkin"
    assert d.severity is Severity.WARNING
    assert d.line == 6
    assert "« Étant donné » absent" in d.message


def test_missing_then():
    [d] = run("- Étant donné un backlog, quand j'exporte.\n")
    assert "« Alors »" in d.message


def test_order_matters():
    [d] = run("- Quand j'exporte, étant donné un backlog, alors...\n")
    assert "« Quand »" in d.message


def test_paragraphs_are_separate_criteria():
    found = run("Étant donné A\nQuand B\nAlors C\n\nLe bouton est bleu.\n")
    assert [d.line for d in found] == [9]


def test_stops_at_next_heading():
    assert run("- Étant donné A, quand B, alors C.\n\n### Notes\nTexte libre.\n") == []


def test_no_section_no_warning():
    story = parse_text("## US-001\nEn tant que PO, je veux X afin de Y.\n")[0]
    assert list(gherkin_rule(story)) == []


def test_word_inside_another_word_does_not_count():
    [d] = run("- Étant donné A, quandary B, alors C.\n")
    assert "« Quand »" in d.message

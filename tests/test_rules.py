import pytest

from story_lint.diagnostics import Severity
from story_lint.parser import parse_text
from story_lint.rules import format_rule


def run(body: str):
    story = parse_text(f"## US-001 Titre\n{body}")[0]
    return list(format_rule(story))


@pytest.mark.parametrize(
    "body",
    [
        "En tant qu'utilisateur, je veux me connecter afin d'accéder à mon espace.",
        "En tant que PO, je veux exporter le backlog afin de le partager.",
        "En tant qu’admin, je souhaite gérer les rôles pour sécuriser l'accès.",
        "en tant que client,\nje voudrais payer en ligne\nafin que ma commande parte.",
    ],
)
def test_well_formed_story(body):
    assert run(body) == []


def test_missing_role():
    [d] = run("Exporter le backlog.")
    assert d.rule == "format"
    assert d.severity is Severity.ERROR
    assert "En tant que" in d.message


def test_missing_need():
    [d] = run("En tant que PO, l'export du backlog afin de le partager.")
    assert d.severity is Severity.ERROR
    assert "je veux" in d.message


def test_missing_benefit_is_a_warning():
    [d] = run("En tant que PO, je veux exporter le backlog.")
    assert d.severity is Severity.WARNING
    assert "afin de" in d.message


def test_parts_must_be_in_order():
    [d] = run("Je veux exporter le backlog, en tant que PO, afin de le partager.")
    assert "je veux" in d.message


def test_empty_story():
    [d] = run("\n### Critères d'acceptation\n- Étant donné...\n")
    assert d.message == "la story n'a pas de description"
    assert d.line == 1


def test_points_to_the_statement_line():
    [d] = run("\n\nExporter le backlog.\n")
    assert d.line == 4


def test_only_reads_text_before_subheadings():
    [d] = run("Exporter.\n### Notes\nEn tant que PO, je veux X afin de Y.\n")
    assert "En tant que" in d.message


def test_benefit_needs_a_real_word():
    [d] = run("En tant que PO, je veux exporter, pourtant rien.")
    assert d.severity is Severity.WARNING

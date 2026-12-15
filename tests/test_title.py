import pytest

from story_lint.diagnostics import Severity
from story_lint.parser import parse_text
from story_lint.rules import title_rule


def run(title: str):
    story = parse_text(f"## {title}\nEn tant que PO, je veux X afin de Y.\n")[0]
    return list(title_rule(story))


@pytest.mark.parametrize(
    "title",
    [
        "US-001 Connexion",
        "US-42 : Export du backlog",
        "US-7 - Paiement en ligne",
        "[US-123] Gestion des rôles",
        "PROJ-1024 — Notifications",
        "BUG-3. Correction du tri",
    ],
)
def test_well_formed_title(title):
    assert run(title) == []


def test_missing_identifier():
    [d] = run("Connexion au compte")
    assert d.rule == "title"
    assert d.severity is Severity.ERROR
    assert "identifiant" in d.message
    assert d.line == 1


@pytest.mark.parametrize("title", ["US001 Connexion", "US- Connexion", "US-1a Login"])
def test_malformed_identifier(title):
    [d] = run(title)
    assert d.severity is Severity.ERROR


def test_missing_label():
    [d] = run("US-001")
    assert d.severity is Severity.WARNING
    assert "libellé" in d.message


def test_missing_label_after_separator():
    [d] = run("US-001 :")
    assert d.severity is Severity.WARNING


def test_too_short_label():
    [d] = run("US-001 Ok")
    assert d.severity is Severity.WARNING
    assert "trop court" in d.message


def test_lowercase_identifier_is_info():
    [d] = run("us-001 Connexion")
    assert d.severity is Severity.INFO
    assert "majuscules" in d.message


def test_empty_title():
    story = parse_text("## \nEn tant que PO, je veux X afin de Y.\n")[0]
    [d] = title_rule(story)
    assert d.severity is Severity.ERROR
    assert d.message == "la story n'a pas de titre"

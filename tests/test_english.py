import pytest

from story_lint.diagnostics import Severity, check
from story_lint.parser import parse_text
from story_lint.rules import (
    BACKLOG_RULES,
    RULES,
    acceptance_criteria_rule,
    format_rule,
    gherkin_rule,
    vague_words_rule,
)

STATEMENT = "As a PO, I want to export the backlog so that I can share it.\n"


def run(rule, body: str):
    return list(rule(parse_text(f"## US-001 Export\n{body}")[0]))


def criterion(text: str, statement: str = STATEMENT):
    return run(gherkin_rule, f"{statement}\n### Acceptance criteria\n- {text}\n")


@pytest.mark.parametrize(
    "body",
    [
        "As a PO, I want to export the backlog so that I can share it.",
        "As an admin, I need to manage roles in order to secure access.",
        "As the buyer, I would like to pay online so I can save time.",
        "as a customer,\ni’d like to track my order\nso that I know when it arrives.",
    ],
)
def test_well_formed_story(body):
    assert run(format_rule, body) == []


@pytest.mark.parametrize(
    ("body", "severity", "expected"),
    [
        ("I want to export the backlog.", Severity.ERROR, "« As a…, I want…"),
        ("As a PO, export the backlog.", Severity.ERROR, "« I want… »"),
        ("As a PO, I want to export it.", Severity.WARNING, "« so that… »"),
    ],
)
def test_message_quotes_the_english_wording(body, severity, expected):
    [d] = run(format_rule, body)
    assert d.severity is severity
    assert expected in d.message


def test_languages_are_not_mixed_in_one_statement():
    [d] = run(format_rule, "En tant que PO, I want to export so that I can share.")
    assert "« je veux… »" in d.message


@pytest.mark.parametrize("heading", ["Acceptance criteria", "Acceptance Criterion"])
def test_acceptance_criteria_section(heading):
    body = f"{STATEMENT}\n### {heading}\n- Given a, when b, then c.\n"
    assert run(acceptance_criteria_rule, body) == []


def test_missing_and_empty_acceptance_criteria():
    [missing] = run(acceptance_criteria_rule, STATEMENT)
    assert missing.message == "aucune section « Acceptance criteria »"
    [empty] = run(acceptance_criteria_rule, f"{STATEMENT}\n### Acceptance criteria\n")
    assert empty.message == "la section « Acceptance criteria » est vide"


def test_complete_criterion():
    assert criterion("Given a backlog, when I export it, then I get a file.") == []


@pytest.mark.parametrize(
    ("text", "missing"),
    [
        ("The export works.", "« Given »"),
        ("Given a backlog, then I get a file.", "« When »"),
        ("Given a backlog, when I export it, I get a file.", "« Then »"),
        ("When I export, then I get a file, given a backlog.", "« When »"),
    ],
)
def test_incomplete_criterion(text, missing):
    [d] = criterion(text)
    assert "« Given…, when…, then… »" in d.message
    assert f"({missing} absent" in d.message


def test_english_criteria_in_a_french_story():
    french = "En tant que PO, je veux exporter le backlog afin de le partager.\n"
    assert criterion("Given a backlog, when I export, then I get it.", french) == []
    [d] = criterion("Given a backlog, when I export.", french)
    assert "« Then »" in d.message
    [d] = criterion("L'export fonctionne.", french)
    assert "« Étant donné »" in d.message


@pytest.mark.parametrize(
    ("text", "term"),
    [
        ("The export is fast.", "« fast »"),
        ("Loading is FASTER than before.", "« fast »"),
        ("I can easily find a story.", "« easy »"),
        ("The page is user friendly.", "« user-friendly »"),
        ("An intuitive screen.", "« intuitive »"),
        ("Sort the results if possible.", "« if possible »"),
        ("Filter by status, owner, and so on.", "« and so on »"),
    ],
)
def test_vague_words(text, term):
    [d] = run(vague_words_rule, f"{STATEMENT}\n{text}")
    assert d.severity is Severity.WARNING
    assert f"flou(s) {term} :" in d.message
    assert d.line == 4


def test_word_shared_by_both_languages_is_reported_once():
    [d] = run(vague_words_rule, f"{STATEMENT}\nA simple, really simple, flexible page.")
    assert "flou(s) « simple », « flexible » :" in d.message


def test_precise_or_longer_words_are_not_vague():
    text = "Breakfast orders load in 2 seconds, with a fast-forward button."
    assert run(vague_words_rule, f"{STATEMENT}\n{text}") == []


def test_english_vague_words_in_a_french_story():
    french = "En tant que PO, je veux une page intuitive afin de gagner du temps.\n"
    [first, second] = run(vague_words_rule, f"{french}\nThe export is quick.")
    assert "« intuitif »" in first.message
    assert "« quick »" in second.message


def test_file_with_both_languages():
    content = f"""## US-001 Export the backlog
{STATEMENT}
### Acceptance criteria
- Given a backlog, when I export it, then I download a file.

## US-002 Import du backlog
En tant que PO, je veux importer un backlog afin de le reprendre.

### Critères d'acceptation
- Étant donné un fichier, quand je l'importe, alors les stories s'affichent.
"""
    stories = parse_text(content)
    assert check(stories, RULES.values(), BACKLOG_RULES.values()) == []

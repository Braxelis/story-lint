from story_lint.diagnostics import Severity
from story_lint.parser import parse_text
from story_lint.rules import vague_words_rule


def run(body: str):
    story = parse_text(f"## US-001 Export\n{body}")[0]
    return list(vague_words_rule(story))


def test_precise_story_is_fine():
    body = "En tant que PO, je veux exporter le backlog en moins de 2 secondes."
    assert run(body) == []


def test_vague_word_is_reported_on_its_line():
    [d] = run("Contexte.\nEn tant que PO, je veux un export rapide.")
    assert d.rule == "vague-words"
    assert d.severity is Severity.WARNING
    assert "« rapide »" in d.message
    assert d.line == 3


def test_inflected_forms_and_case():
    [d] = run("Des écrans INTUITIFS, une page Conviviale, exporter facilement.")
    assert "« intuitif »" in d.message
    assert "« convivial »" in d.message
    assert "« facile »" in d.message


def test_one_diagnostic_per_line_without_duplicates():
    [d] = run("Simple, simple et encore simple.")
    assert d.message.count("« simple »") == 1


def test_multi_word_terms():
    [d] = run("Afficher les filtres si possible, les tris, etc.")
    assert "« si possible »" in d.message
    assert "« etc. »" in d.message


def test_words_inside_other_words_are_ignored():
    assert run("La simplification du rapidographe, un dossier performance-test.") == []


def test_headings_and_code_blocks_are_ignored():
    body = "### Export rapide\n```\nmode = 'rapide'\n```\nTexte précis."
    assert run(body) == []


def test_criteria_are_checked_too():
    body = (
        "### Critères d'acceptation\n"
        "- Étant donné un backlog, quand j'exporte, alors l'export est rapide."
    )
    [d] = run(body)
    assert d.line == 3

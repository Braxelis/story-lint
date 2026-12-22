from html.parser import HTMLParser

from story_lint.cli import main
from story_lint.diagnostics import Diagnostic, Severity
from story_lint.html_report import FileResult, render_html
from story_lint.parser import parse_text

_ERROR = "## US-003 Export\nExporter le backlog.\n"
_CLEAN = (
    "## US-001 Connexion au compte\n"
    "En tant que client, je veux me connecter afin de commander.\n"
    "\n### Critères d'acceptation\n"
    "- Étant donné un compte, quand je valide, alors j'accède à mon espace.\n"
)


class _Balance(HTMLParser):
    """Vérifie que chaque balise ouverte est bien refermée, dans l'ordre."""

    def __init__(self):
        super().__init__()
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag != "meta":
            self.stack.append(tag)

    def handle_endtag(self, tag):
        assert self.stack.pop() == tag


def _write(tmp_path, name, content):
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    return str(path)


def _cards(page):
    return page.split("<article>")[1:]


def test_html_output_is_one_well_formed_page(tmp_path, capsys):
    bad = _write(tmp_path, "ko.md", _ERROR)
    good = _write(tmp_path, "ok.md", _CLEAN)
    assert main(["--format", "html", bad, good]) == 1
    page = capsys.readouterr().out
    assert page.startswith("<!DOCTYPE html>")
    assert page.count("<html") == 1
    assert page.count("<section>") == 2
    balance = _Balance()
    balance.feed(page)
    assert balance.stack == []


def test_html_exit_code_is_zero_without_errors(tmp_path, capsys):
    assert main(["--format", "html", _write(tmp_path, "ok.md", _CLEAN)]) == 0
    assert "Aucun problème" in capsys.readouterr().out


def test_diagnostics_are_grouped_under_their_story():
    stories = parse_text("## US-001 Un\ntexte\n## US-002 Deux\ntexte\n## US-003 Trois")
    diagnostics = [
        Diagnostic("format", Severity.ERROR, "dans la une", 2),
        Diagnostic("title", Severity.WARNING, "titre de la deux", 3),
    ]
    first, second, third = _cards(
        render_html([FileResult("b.md", stories, diagnostics)])
    )
    assert "dans la une" in first and "titre de la deux" not in first
    assert "titre de la deux" in second and 'class="level warning"' in second
    assert "Aucun problème" in third


def test_content_from_the_backlog_is_escaped():
    stories = parse_text("## US-001 <script>alert(1)</script> & co")
    diagnostics = [Diagnostic("format", Severity.ERROR, "terme <b>", 1)]
    page = render_html([FileResult("a<b>.md", stories, diagnostics)])
    assert "<script>" not in page and "<b>" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt; &amp; co" in page


def test_empty_backlog_still_renders():
    page = render_html([FileResult("vide.md", [], [])])
    assert "0 User Story(s) analysée(s), aucun problème" in page

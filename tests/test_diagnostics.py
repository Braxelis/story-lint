from story_lint import cli
from story_lint.diagnostics import Diagnostic, Severity, check, summary
from story_lint.parser import parse_text

BACKLOG = "## US-001 Connexion\nEn tant que...\n\n## US-002 Export\nExporter.\n"


def no_body(story):
    if not story.text.lower().startswith("en tant que"):
        yield Diagnostic("demo", Severity.ERROR, "pas de « En tant que »", story.line)


def always_info(story):
    yield Diagnostic("info", Severity.INFO, "vue", story.line)


def test_format_line():
    d = Diagnostic("format", Severity.WARNING, "story mal formée", 12)
    assert (
        d.format("backlog.md")
        == "backlog.md:12: avertissement [format] story mal formée"
    )


def test_check_applies_every_rule_and_sorts_by_line():
    found = check(parse_text(BACKLOG), [always_info, no_body])
    assert [(d.line, d.rule) for d in found] == [(1, "info"), (4, "demo"), (4, "info")]


def test_check_without_rules():
    assert check(parse_text(BACKLOG), []) == []


def test_summary():
    found = check(parse_text(BACKLOG), [always_info, no_body])
    assert summary(found) == "1 erreur(s), 2 info(s)"
    assert summary([]) == "aucun problème"


def test_cli_prints_diagnostics(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli, "RULES", {"no-body": no_body})
    path = tmp_path / "backlog.md"
    path.write_text(BACKLOG, encoding="utf-8")
    assert cli.main([str(path)]) == 1
    out = capsys.readouterr().out
    assert f"{path}:4: erreur [demo] pas de « En tant que »" in out
    assert "2 User Story(s) analysée(s), 1 erreur(s)" in out

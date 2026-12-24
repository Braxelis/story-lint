import json

import pytest

from story_lint.cli import main
from story_lint.config import CONFIG_NAME, Config, ConfigError, load_config
from story_lint.diagnostics import Diagnostic, Severity

KNOWN = ("title", "size")
STORY = (
    "## US-001 Recherche produit\n"
    "En tant que client, je veux chercher un produit afin de le commander.\n"
)


@pytest.fixture(autouse=True)
def project(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "backlog.md").write_text(STORY + "\n" + STORY, encoding="utf-8")
    return tmp_path


def _config(folder, content, name=CONFIG_NAME):
    (folder / name).write_text(content, encoding="utf-8")


def test_everything_is_enabled_without_file():
    assert load_config(None, KNOWN) == Config()


def test_rules_can_be_disabled_or_enabled(project):
    _config(project, "[rules]\nsize = false\ntitle = true\n")
    config = load_config(None, KNOWN)
    assert not config.is_enabled("size")
    assert config.is_enabled("title")


def test_empty_file_changes_nothing(project):
    _config(project, "")
    assert load_config(None, KNOWN) == Config()


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("[rules\n", "TOML invalide"),
        ("[rule]\nsize = false\n", "clé inconnue « rule »"),
        ("rules = 1\n", "doit être une section"),
        ("[rules]\nsise = false\n", "règle inconnue « sise »"),
        ('[rules]\nsize = "non"\n', "attend true, false ou un niveau"),
        ('[rules]\nsize = "Error"\n', "attend true, false ou un niveau"),
        ("[rules]\nsize = 1\n", "attend true, false ou un niveau"),
        ("[rules]\nsize = []\n", "attend true, false ou un niveau"),
    ],
)
def test_invalid_config_is_refused(project, content, message):
    _config(project, content)
    with pytest.raises(ConfigError, match=message):
        load_config(None, KNOWN)


def test_cli_applies_story_and_backlog_rules(project, capsys):
    assert main(["backlog.md"]) == 1
    out = capsys.readouterr().out
    assert "[acceptance-criteria]" in out and "[duplicate-id]" in out

    _config(project, "[rules]\nacceptance-criteria = false\nduplicate-id = false\n")
    assert main(["backlog.md"]) == 0
    assert "aucun problème" in capsys.readouterr().out


def test_cli_config_option_replaces_default_file(project, capsys):
    _config(project, "[rules]\nacceptance-criteria = false\n")
    _config(project, "[rules]\nduplicate-id = false\n", name="autre.toml")
    assert main(["--config", "autre.toml", "backlog.md"]) == 1
    out = capsys.readouterr().out
    assert "[acceptance-criteria]" in out and "[duplicate-id]" not in out


@pytest.mark.parametrize("content", [None, "[rules]\ninconnue = false\n"])
def test_cli_config_error_exits_with_two(project, capsys, content):
    if content is not None:
        _config(project, content, name="autre.toml")
    assert main(["--config", "autre.toml", "backlog.md"]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "autre.toml" in captured.err


@pytest.mark.parametrize(
    ("level", "severity"),
    [
        ("error", Severity.ERROR),
        ("warning", Severity.WARNING),
        ("info", Severity.INFO),
    ],
)
def test_severity_is_replaced_only_for_configured_rule(project, level, severity):
    _config(project, f'[rules]\nsize = "{level}"\ntitle = true\n')
    config = load_config(None, KNOWN)
    assert config.is_enabled("size")
    size = Diagnostic("size", Severity.WARNING, "trop longue", 1)
    title = Diagnostic("title", Severity.WARNING, "trop court", 1)
    assert config.apply_severities([size, title]) == [
        Diagnostic("size", severity, "trop longue", 1),
        title,
    ]


def test_cli_lowered_severity_no_longer_fails(project, capsys):
    _config(
        project, '[rules]\nacceptance-criteria = "warning"\nduplicate-id = "info"\n'
    )
    assert main(["backlog.md"]) == 0
    out = capsys.readouterr().out
    assert "avertissement [acceptance-criteria]" in out
    assert "info [duplicate-id]" in out
    assert main(["--strict", "backlog.md"]) == 1


def test_cli_raised_severity_fails_and_reaches_json(project, capsys):
    (project / "backlog.md").write_text(
        STORY + "\n### Critères d'acceptation\n- La recherche marche.\n",
        encoding="utf-8",
    )
    assert main(["backlog.md"]) == 0
    capsys.readouterr()

    _config(project, '[rules]\ngherkin = "error"\n')
    assert main(["--format", "json", "backlog.md"]) == 1
    report = json.loads(capsys.readouterr().out)["files"][0]
    assert report["summary"] == {"error": 1, "warning": 0, "info": 0}
    assert report["diagnostics"][0]["severity"] == "error"

import pytest

from story_lint.cli import main
from story_lint.config import CONFIG_NAME, Config, ConfigError, load_config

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
        ('[rules]\nsize = "non"\n', "attend true ou false"),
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

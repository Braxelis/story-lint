from story_lint.cli import main


def test_cli_lists_stories(tmp_path, capsys):
    path = tmp_path / "backlog.md"
    path.write_text(
        "## US-001 Connexion\nEn tant que client, je veux me connecter afin de commander.\n"
        "\n### Critères d'acceptation\n- Étant donné un compte, quand je valide, alors...\n",
        encoding="utf-8",
    )
    assert main([str(path)]) == 0
    assert "1 User Story(s) analysée(s), aucun problème" in capsys.readouterr().out


def test_cli_missing_file(capsys):
    assert main(["introuvable.md"]) == 2
    assert "impossible de lire" in capsys.readouterr().err

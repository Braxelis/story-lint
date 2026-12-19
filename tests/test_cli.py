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


def test_cli_reports_duplicate_ids(tmp_path, capsys):
    story = (
        "En tant que client, je veux me connecter afin de commander.\n"
        "\n### Critères d'acceptation\n"
        "- Étant donné un compte, quand je valide, alors j'accède à mon espace.\n"
    )
    path = tmp_path / "backlog.md"
    path.write_text(
        f"## US-001 Connexion\n{story}\n## US-001 Déconnexion\n{story}",
        encoding="utf-8",
    )
    main([str(path)])
    out = capsys.readouterr().out
    assert (
        f"{path}:7: erreur [duplicate-id] l'identifiant « US-001 » est déjà utilisé ligne 1"
        in out
    )


_CLEAN = (
    "## US-001 Connexion au compte\n"
    "En tant que client, je veux me connecter afin de commander.\n"
    "\n### Critères d'acceptation\n"
    "- Étant donné un compte, quand je valide, alors j'accède à mon espace.\n"
)
_WARNING_ONLY = (
    "## US-002 Recherche produit\n"
    "En tant que client, je veux chercher un produit afin de le commander.\n"
    "\n### Critères d'acceptation\n"
    "- Étant donné un catalogue, quand je cherche, alors la réponse est rapide.\n"
)
_ERROR = "## US-003 Export\nExporter le backlog.\n"


def _write(tmp_path, name, content):
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    return str(path)


def test_exit_code_is_zero_without_errors(tmp_path):
    assert main([_write(tmp_path, "ok.md", _CLEAN)]) == 0


def test_exit_code_ignores_warnings_by_default(tmp_path, capsys):
    assert main([_write(tmp_path, "warn.md", _WARNING_ONLY)]) == 0
    assert "[vague-words]" in capsys.readouterr().out


def test_exit_code_is_one_on_error(tmp_path):
    assert main([_write(tmp_path, "ko.md", _ERROR)]) == 1


def test_strict_fails_on_warnings(tmp_path):
    assert main(["--strict", _write(tmp_path, "warn.md", _WARNING_ONLY)]) == 1


def test_all_files_are_checked_before_failing(tmp_path, capsys):
    bad = _write(tmp_path, "ko.md", _ERROR)
    good = _write(tmp_path, "ok.md", _CLEAN)
    assert main([bad, good]) == 1
    out = capsys.readouterr().out
    assert f"{bad}: 1 User Story(s)" in out
    assert f"{good}: 1 User Story(s)" in out

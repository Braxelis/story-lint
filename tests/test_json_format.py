import json

from story_lint.cli import main
from story_lint.diagnostics import Diagnostic, Severity

_ERROR = "## US-003 Export\nExporter le backlog.\n"
_CLEAN = (
    "## US-001 Connexion au compte\n"
    "En tant que client, je veux me connecter afin de commander.\n"
    "\n### Critères d'acceptation\n"
    "- Étant donné un compte, quand je valide, alors j'accède à mon espace.\n"
)


def _write(tmp_path, name, content):
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    return str(path)


def test_diagnostic_to_dict():
    diagnostic = Diagnostic("format", Severity.WARNING, "message", 4)
    assert diagnostic.to_dict() == {
        "line": 4,
        "severity": "warning",
        "rule": "format",
        "message": "message",
    }


def test_json_output_is_a_single_valid_document(tmp_path, capsys):
    bad = _write(tmp_path, "ko.md", _ERROR)
    good = _write(tmp_path, "ok.md", _CLEAN)
    assert main(["--format", "json", bad, good]) == 1
    data = json.loads(capsys.readouterr().out)
    files = {entry["path"]: entry for entry in data["files"]}
    assert list(files) == [bad, good]
    assert files[good] == {
        "path": good,
        "stories": 1,
        "summary": {"error": 0, "warning": 0, "info": 0},
        "diagnostics": [],
    }
    rules = {d["rule"] for d in files[bad]["diagnostics"]}
    assert {"format", "acceptance-criteria"} <= rules
    assert files[bad]["summary"]["error"] >= 2


def test_json_keeps_accents_readable(tmp_path, capsys):
    main(["--format", "json", _write(tmp_path, "ko.md", _ERROR)])
    out = capsys.readouterr().out
    assert "« Critères d'acceptation »" in out
    assert "\\u00" not in out


def test_text_is_still_the_default(tmp_path, capsys):
    main([_write(tmp_path, "ok.md", _CLEAN)])
    assert "aucun problème" in capsys.readouterr().out


def test_unknown_format_is_rejected(tmp_path, capsys):
    try:
        main(["--format", "xml", _write(tmp_path, "ok.md", _CLEAN)])
    except SystemExit as exit_:
        assert exit_.code == 2
    else:
        raise AssertionError("argparse aurait dû refuser le format")

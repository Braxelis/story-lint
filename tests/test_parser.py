from story_lint.parser import parse_file, parse_text

SAMPLE = """# Backlog

Introduction ignorée.

## US-001 Connexion
En tant qu'utilisateur, je veux me connecter afin d'accéder à mon espace.

## US-002 Export
En tant que PO, je veux exporter le backlog afin de le partager.
"""


def test_finds_every_story():
    stories = parse_text(SAMPLE)
    assert [s.title for s in stories] == ["US-001 Connexion", "US-002 Export"]


def test_keeps_line_numbers():
    stories = parse_text(SAMPLE)
    assert [s.line for s in stories] == [5, 8]


def test_body_excludes_title_and_preamble():
    first = parse_text(SAMPLE)[0]
    assert first.text.startswith("En tant qu'utilisateur")
    assert "Introduction" not in first.text


def test_empty_file_has_no_story():
    assert parse_text("") == []


def test_parse_file(tmp_path):
    path = tmp_path / "backlog.md"
    path.write_text(SAMPLE, encoding="utf-8")
    assert len(parse_file(path)) == 2

from story_lint.diagnostics import Severity, check
from story_lint.parser import parse_text
from story_lint.rules import BACKLOG_RULES, duplicate_id_rule

BODY = "En tant que PO, je veux X afin de Y.\n\n"


def backlog(*titles: str) -> str:
    return "".join(f"## {title}\n{BODY}" for title in titles)


def run(*titles: str):
    return list(duplicate_id_rule(parse_text(backlog(*titles))))


def test_unique_identifiers():
    assert run("US-001 Connexion", "US-002 Export", "PROJ-001 Paiement") == []


def test_duplicate_reported_on_second_occurrence():
    [d] = run("US-001 Connexion", "US-002 Export", "US-001 Déconnexion")
    assert d.rule == "duplicate-id"
    assert d.severity is Severity.ERROR
    assert d.line == 7
    assert d.message == "l'identifiant « US-001 » est déjà utilisé ligne 1"


def test_each_repeat_points_to_first_occurrence():
    found = run("US-1 A propos", "US-1 Contact", "US-1 Mentions")
    assert [(d.line, d.message.endswith("ligne 1")) for d in found] == [
        (4, True),
        (7, True),
    ]


def test_case_and_brackets_do_not_hide_duplicates():
    found = run("[US-010] Connexion", "us-010 Connexion bis")
    assert [d.line for d in found] == [4]
    assert "« US-010 »" in found[0].message


def test_titles_without_identifier_are_ignored():
    assert run("Connexion", "Connexion", "") == []


def test_prefix_is_part_of_identifier():
    assert run("US-1 Connexion", "BUG-1 Connexion") == []


def test_check_runs_backlog_rules():
    stories = parse_text(backlog("US-001 Connexion", "US-001 Export"))
    found = check(stories, [], BACKLOG_RULES.values())
    assert [(d.line, d.rule) for d in found] == [(4, "duplicate-id")]

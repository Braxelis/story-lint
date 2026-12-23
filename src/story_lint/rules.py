"""Règles de vérification des User Stories.

Chaque règle est une fonction ``Story -> Iterable[Diagnostic]``.
Elles sont ajoutées une par une (voir ROADMAP.md).
"""

from __future__ import annotations

import re
from collections.abc import Iterator

from .diagnostics import BacklogRule, Diagnostic, Rule, Severity
from .parser import Story

_APOSTROPHE = "['’]"
_ROLE = re.compile(rf"\ben tant qu(?:e\b|{_APOSTROPHE})", re.IGNORECASE)
_NEED = re.compile(r"\bje (?:veux|voudrais|souhaite)\b", re.IGNORECASE)
_BENEFIT = re.compile(
    rf"\b(?:afin (?:de\b|d{_APOSTROPHE}|que\b)|pour\b)", re.IGNORECASE
)


def _statement(story: Story) -> tuple[str, int]:
    """Premier paragraphe de la story (avant tout sous-titre) et sa ligne."""
    lines: list[str] = []
    start = story.line
    for offset, raw in enumerate(story.body, start=1):
        text = raw.strip()
        if text.startswith("#"):
            break
        if not text:
            if lines:
                break
            continue
        if not lines:
            start = story.line + offset
        lines.append(text)
    return " ".join(lines), start


def format_rule(story: Story) -> Iterator[Diagnostic]:
    """La story suit « En tant que…, je veux…, afin de… »."""
    statement, line = _statement(story)
    if not statement:
        yield Diagnostic(
            "format", Severity.ERROR, "la story n'a pas de description", line
        )
        return
    role = _ROLE.search(statement)
    if not role:
        yield Diagnostic(
            "format",
            Severity.ERROR,
            "la story ne suit pas « En tant que…, je veux…, afin de… »",
            line,
        )
        return
    need = _NEED.search(statement, role.end())
    if not need:
        yield Diagnostic(
            "format", Severity.ERROR, "le besoin (« je veux… ») est absent", line
        )
        return
    if not _BENEFIT.search(statement, need.end()):
        yield Diagnostic(
            "format",
            Severity.WARNING,
            "le bénéfice (« afin de… ») est absent",
            line,
        )


_CRITERIA_HEADING = re.compile(
    rf"^#{{3,6}}\s+crit[eè]res?\s+d(?:e\s+|{_APOSTROPHE})acceptation\b",
    re.IGNORECASE,
)


def acceptance_criteria_rule(story: Story) -> Iterator[Diagnostic]:
    """La story a une section « Critères d'acceptation » non vide."""
    for offset, raw in enumerate(story.body, start=1):
        if not _CRITERIA_HEADING.match(raw.strip()):
            continue
        heading_line = story.line + offset
        for following in story.body[offset:]:
            text = following.strip()
            if text.startswith("#"):
                break
            if text:
                return
        yield Diagnostic(
            "acceptance-criteria",
            Severity.WARNING,
            "la section « Critères d'acceptation » est vide",
            heading_line,
        )
        return
    yield Diagnostic(
        "acceptance-criteria",
        Severity.ERROR,
        "aucune section « Critères d'acceptation »",
        story.line,
    )


_LIST_ITEM = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
_GIVEN = re.compile(r"\b[ée]tant donn[ée]e?s?\b", re.IGNORECASE)
_WHEN = re.compile(rf"\b(?:quand\b|lorsqu(?:e\b|{_APOSTROPHE}))", re.IGNORECASE)
_THEN = re.compile(r"\balors\b", re.IGNORECASE)


def _criteria(story: Story) -> list[tuple[str, int]]:
    """Critères de la section « Critères d'acceptation », avec leur ligne.

    Chaque élément de liste est un critère ; les lignes qui suivent sans puce
    le complètent. Sans liste, chaque paragraphe compte pour un critère.
    """
    criteria: list[tuple[list[str], int]] = []
    in_section = False
    new_paragraph = True
    for offset, raw in enumerate(story.body, start=1):
        text = raw.strip()
        if text.startswith("#"):
            if in_section:
                break
            in_section = bool(_CRITERIA_HEADING.match(text))
            continue
        if not in_section:
            continue
        if not text:
            new_paragraph = True
            continue
        item = _LIST_ITEM.match(text)
        if item or new_paragraph:
            criteria.append(([], story.line + offset))
            text = text[item.end() :] if item else text
        criteria[-1][0].append(text)
        new_paragraph = False
    return [(" ".join(parts), line) for parts, line in criteria]


def gherkin_rule(story: Story) -> Iterator[Diagnostic]:
    """Chaque critère suit « Étant donné…, quand…, alors… », dans cet ordre."""
    for criterion, line in _criteria(story):
        given = _GIVEN.search(criterion)
        when = _WHEN.search(criterion, given.end()) if given else None
        then = _THEN.search(criterion, when.end()) if when else None
        if then:
            continue
        missing = (
            "« Étant donné »" if not given else "« Quand »" if not when else "« Alors »"
        )
        yield Diagnostic(
            "gherkin",
            Severity.WARNING,
            "le critère ne suit pas « Étant donné…, quand…, alors… » "
            f"({missing} absent ou mal placé)",
            line,
        )


_TITLE = re.compile(
    r"^\[?(?P<id>[A-Za-z]{1,10}-\d+)\]?(?![\w-])\s*[:\-–—.]?\s*(?P<label>.*)$"
)
_MIN_LABEL_WORDS = 2


def title_rule(story: Story) -> Iterator[Diagnostic]:
    """Le titre commence par un identifiant (US-123) suivi d'un libellé."""
    title = story.title.strip()
    if not title:
        yield Diagnostic(
            "title", Severity.ERROR, "la story n'a pas de titre", story.line
        )
        return
    match = _TITLE.match(title)
    if not match:
        yield Diagnostic(
            "title",
            Severity.ERROR,
            "le titre ne commence pas par un identifiant (ex. « US-123 »)",
            story.line,
        )
        return
    identifier, label = match["id"], match["label"].strip()
    if identifier != identifier.upper():
        yield Diagnostic(
            "title",
            Severity.INFO,
            f"l'identifiant « {identifier} » devrait être en majuscules",
            story.line,
        )
    if not label:
        yield Diagnostic(
            "title",
            Severity.WARNING,
            "le titre n'a pas de libellé après l'identifiant",
            story.line,
        )
    elif len(label.split()) < _MIN_LABEL_WORDS and len(label) < 4:
        yield Diagnostic(
            "title",
            Severity.WARNING,
            f"le libellé « {label} » est trop court pour être compris",
            story.line,
        )


MAX_STATEMENT_WORDS = 50
MAX_CRITERIA = 7
MAX_BODY_LINES = 40


def size_rule(story: Story) -> Iterator[Diagnostic]:
    """Alerte quand la story est trop grosse : c'est souvent qu'il faut la découper."""
    statement, line = _statement(story)
    words = len(statement.split())
    if words > MAX_STATEMENT_WORDS:
        yield Diagnostic(
            "size",
            Severity.WARNING,
            f"la description fait {words} mots (max. {MAX_STATEMENT_WORDS}) : "
            "la story porte peut-être plusieurs besoins",
            line,
        )
    criteria = _criteria(story)
    if len(criteria) > MAX_CRITERIA:
        yield Diagnostic(
            "size",
            Severity.WARNING,
            f"{len(criteria)} critères d'acceptation (max. {MAX_CRITERIA}) : "
            "pensez à découper la story",
            criteria[0][1],
        )
    body_lines = sum(1 for raw in story.body if raw.strip())
    if body_lines > MAX_BODY_LINES:
        yield Diagnostic(
            "size",
            Severity.INFO,
            f"la story fait {body_lines} lignes (max. {MAX_BODY_LINES}) : "
            "elle tiendra difficilement dans un sprint",
            story.line,
        )


_VAGUE_WORDS = {
    "rapide": r"rapides?|rapidement",
    "facile": r"faciles?|facilement",
    "simple": r"simples?|simplement",
    "intuitif": r"intuitif|intuitive|intuitifs|intuitives|intuitivement",
    "convivial": r"convivial|conviviale|conviviaux|conviviales",
    "ergonomique": r"ergonomiques?",
    "efficace": r"efficaces?|efficacement",
    "performant": r"performante?s?",
    "optimal": r"optimal|optimale|optimaux|optimales",
    "fluide": r"fluides?",
    "moderne": r"modernes?",
    "flexible": r"flexibles?",
    "robuste": r"robustes?",
    "user-friendly": r"user-friendly",
    "si possible": r"si possible",
    "etc.": r"etc\.?",
}
_VAGUE = re.compile(
    r"(?<![\w-])(?:"
    + "|".join(
        f"(?P<w{i}>{pattern})" for i, pattern in enumerate(_VAGUE_WORDS.values())
    )
    + r")(?![\w-])",
    re.IGNORECASE,
)
_VAGUE_NAMES = list(_VAGUE_WORDS)


def vague_words_rule(story: Story) -> Iterator[Diagnostic]:
    """Signale les termes flous (rapide, facile…) qu'on ne peut pas tester."""
    in_code = False
    for offset, raw in enumerate(story.body, start=1):
        text = raw.strip()
        if text.startswith("```"):
            in_code = not in_code
            continue
        if in_code or text.startswith("#"):
            continue
        found: list[str] = []
        for match in _VAGUE.finditer(text):
            name = _VAGUE_NAMES[int(match.lastgroup[1:])]
            if name not in found:
                found.append(name)
        if not found:
            continue
        terms = ", ".join(f"« {name} »" for name in found)
        yield Diagnostic(
            "vague-words",
            Severity.WARNING,
            f"terme(s) flou(s) {terms} : précisez une valeur mesurable",
            story.line + offset,
        )


RULES: dict[str, Rule] = {
    "title": title_rule,
    "format": format_rule,
    "acceptance-criteria": acceptance_criteria_rule,
    "gherkin": gherkin_rule,
    "size": size_rule,
    "vague-words": vague_words_rule,
}


def _identifier(story: Story) -> str | None:
    """Identifiant du titre (« US-123 »), en majuscules, ou ``None``."""
    match = _TITLE.match(story.title.strip())
    return match["id"].upper() if match else None


def duplicate_id_rule(stories: list[Story]) -> Iterator[Diagnostic]:
    """Chaque identifiant de story n'est utilisé qu'une fois dans le fichier.

    La première occurrence est considérée comme la bonne ; chaque reprise
    suivante est signalée, avec la ligne de la première.
    """
    first_seen: dict[str, int] = {}
    for story in stories:
        identifier = _identifier(story)
        if identifier is None:
            continue
        if identifier not in first_seen:
            first_seen[identifier] = story.line
            continue
        yield Diagnostic(
            "duplicate-id",
            Severity.ERROR,
            f"l'identifiant « {identifier} » est déjà utilisé "
            f"ligne {first_seen[identifier]}",
            story.line,
        )


BACKLOG_RULES: dict[str, BacklogRule] = {"duplicate-id": duplicate_id_rule}

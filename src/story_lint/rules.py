"""Règles de vérification des User Stories.

Chaque règle est une fonction ``Story -> Iterable[Diagnostic]``.
Elles sont ajoutées une par une (voir ROADMAP.md).
"""

from __future__ import annotations

import re
from collections.abc import Iterator

from .diagnostics import Diagnostic, Rule, Severity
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


RULES: list[Rule] = [format_rule, acceptance_criteria_rule]

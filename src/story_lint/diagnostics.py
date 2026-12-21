"""Modèle des problèmes détectés et leur affichage."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from enum import Enum

from .parser import Story


class Severity(str, Enum):
    """Gravité d'un problème."""

    ERROR = "erreur"
    WARNING = "avertissement"
    INFO = "info"


@dataclass(frozen=True)
class Diagnostic:
    """Un problème trouvé dans une User Story."""

    rule: str
    severity: Severity
    message: str
    line: int

    def format(self, path: str) -> str:
        """Ligne lisible, au format ``fichier:ligne: niveau [règle] message``."""
        return f"{path}:{self.line}: {self.severity.value} [{self.rule}] {self.message}"

    def to_dict(self) -> dict[str, object]:
        """Représentation pour la sortie JSON (gravité en code stable anglais)."""
        return {
            "line": self.line,
            "severity": self.severity.name.lower(),
            "rule": self.rule,
            "message": self.message,
        }


Rule = Callable[[Story], Iterable[Diagnostic]]
"""Une règle reçoit une story et renvoie les problèmes qu'elle y trouve."""

BacklogRule = Callable[[list[Story]], Iterable[Diagnostic]]
"""Une règle de backlog voit toutes les stories à la fois (ex. doublons)."""


def check(
    stories: Iterable[Story],
    rules: Iterable[Rule],
    backlog_rules: Iterable[BacklogRule] = (),
) -> list[Diagnostic]:
    """Applique chaque règle à chaque story, puis les règles de backlog.

    Les résultats sont triés par ligne.
    """
    stories = list(stories)
    rules = list(rules)
    found = [d for story in stories for rule in rules for d in rule(story)]
    found += [d for rule in backlog_rules for d in rule(stories)]
    return sorted(found, key=lambda d: (d.line, d.rule))


def summary(diagnostics: Iterable[Diagnostic]) -> str:
    """Résumé du type « 2 erreur(s), 1 avertissement(s) »."""
    counts = {severity: 0 for severity in Severity}
    for diagnostic in diagnostics:
        counts[diagnostic.severity] += 1
    if not any(counts.values()):
        return "aucun problème"
    parts = [f"{n} {severity.value}(s)" for severity, n in counts.items() if n]
    return ", ".join(parts)

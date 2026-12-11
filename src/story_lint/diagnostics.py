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


Rule = Callable[[Story], Iterable[Diagnostic]]
"""Une règle reçoit une story et renvoie les problèmes qu'elle y trouve."""


def check(stories: Iterable[Story], rules: Iterable[Rule]) -> list[Diagnostic]:
    """Applique chaque règle à chaque story, résultats triés par ligne."""
    rules = list(rules)
    found = [d for story in stories for rule in rules for d in rule(story)]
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

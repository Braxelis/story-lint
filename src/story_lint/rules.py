"""Règles de vérification des User Stories.

Chaque règle est une fonction ``Story -> Iterable[Diagnostic]``.
Elles seront ajoutées une par une (voir ROADMAP.md).
"""

from __future__ import annotations

from .diagnostics import Rule

RULES: list[Rule] = []

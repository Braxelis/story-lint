"""Lecture d'un fichier Markdown de User Stories.

Chaque story commence par un titre de niveau 2 (``## ...``).
Tout ce qui suit, jusqu'au prochain titre de niveau 2, constitue son contenu.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Story:
    """Une User Story extraite du fichier."""

    title: str
    line: int
    body: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(self.body).strip()


def parse_text(content: str) -> list[Story]:
    """Découpe un texte Markdown en User Stories."""
    stories: list[Story] = []
    current: Story | None = None
    for number, raw in enumerate(content.splitlines(), start=1):
        if raw.startswith("## "):
            current = Story(title=raw[3:].strip(), line=number)
            stories.append(current)
        elif current is not None:
            current.body.append(raw.rstrip())
    return stories


def parse_file(path: str | Path) -> list[Story]:
    """Lit un fichier Markdown et renvoie ses User Stories."""
    return parse_text(Path(path).read_text(encoding="utf-8"))

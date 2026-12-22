"""Rapport HTML autonome : une seule page, sans script ni ressource externe."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from html import escape

from .diagnostics import Diagnostic, Severity, summary
from .parser import Story

_STYLE = """
:root { color-scheme: light dark; --bg: #f6f7f9; --card: #fff; --text: #1c2430;
  --muted: #5b6675; --line: #dde2e9; --error: #b3261e; --warning: #8a5300;
  --info: #1f5fae; --ok: #1b6e3c; }
@media (prefers-color-scheme: dark) { :root { --bg: #12161c; --card: #1b212a;
  --text: #e6eaf0; --muted: #9aa6b5; --line: #2e3743; --error: #ff8a80;
  --warning: #f2b45c; --info: #8ab8f5; --ok: #7fd19b; } }
* { box-sizing: border-box; }
body { margin: 0 auto; max-width: 60rem; padding: 2rem 1rem; background: var(--bg);
  color: var(--text); font: 1rem/1.5 system-ui, sans-serif; overflow-wrap: anywhere; }
h1 { font-size: 1.6rem; }
h2 { font-size: 1.2rem; margin: 2rem 0 0; }
h3 { font-size: 1rem; margin: 0; }
p { margin: .25rem 0 1rem; color: var(--muted); }
article { margin: .75rem 0; padding: 1rem; background: var(--card);
  border: 1px solid var(--line); border-radius: .5rem; }
article p { margin: .25rem 0 0; }
ul { list-style: none; margin: .75rem 0 0; padding: 0; }
li { padding: .5rem 0; border-top: 1px solid var(--line); }
.level { font-weight: 600; }
.error { color: var(--error); }
.warning { color: var(--warning); }
.info { color: var(--info); }
.ok { color: var(--ok); }
""".strip()


@dataclass(frozen=True)
class FileResult:
    """Résultat de l'analyse d'un fichier."""

    path: str
    stories: list[Story]
    diagnostics: list[Diagnostic]


def render_html(results: Iterable[FileResult]) -> str:
    """Page HTML complète : une section par fichier, une carte par story."""
    sections = "\n".join(_file_section(result) for result in results)
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rapport story-lint</title>
<style>
{_STYLE}
</style>
</head>
<body>
<h1>Rapport story-lint</h1>
{sections}
</body>
</html>"""


def _file_section(result: FileResult) -> str:
    cards = "\n".join(
        _story_card(story, diagnostics)
        for story, diagnostics in _by_story(result.stories, result.diagnostics)
    )
    return f"""<section>
<h2>{escape(result.path)}</h2>
<p>{len(result.stories)} User Story(s) analysée(s), {summary(result.diagnostics)}</p>
{cards}
</section>"""


def _by_story(
    stories: list[Story], diagnostics: list[Diagnostic]
) -> list[tuple[Story, list[Diagnostic]]]:
    """Rattache chaque problème à la story dont les lignes le contiennent."""
    ends = [story.line for story in stories[1:]] + [float("inf")]
    return [
        (story, [d for d in diagnostics if story.line <= d.line < end])
        for story, end in zip(stories, ends)
    ]


def _story_card(story: Story, diagnostics: list[Diagnostic]) -> str:
    title = escape(story.title) or "(sans titre)"
    if diagnostics:
        items = "\n".join(_item(d) for d in diagnostics)
        content = f"<ul>\n{items}\n</ul>"
    else:
        content = '<p class="ok">Aucun problème</p>'
    return f"""<article>
<h3>{title}</h3>
<p>Ligne {story.line}</p>
{content}
</article>"""


def _item(diagnostic: Diagnostic) -> str:
    severity: Severity = diagnostic.severity
    return (
        f'<li><span class="level {severity.name.lower()}">{severity.value}</span> '
        f"<code>{escape(diagnostic.rule)}</code> ligne {diagnostic.line} : "
        f"{escape(diagnostic.message)}</li>"
    )

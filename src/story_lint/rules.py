"""Règles de vérification des User Stories.

Chaque règle est une fonction ``Story -> Iterable[Diagnostic]``.
Elles sont ajoutées une par une (voir ROADMAP.md).
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from functools import lru_cache

from .diagnostics import BacklogRule, Diagnostic, Rule, Severity
from .parser import Story

_APOSTROPHE = "['’]"


@dataclass(frozen=True)
class _Language:
    """Tournures attendues dans une langue, et leur libellé dans les messages."""

    role: re.Pattern[str]
    need: re.Pattern[str]
    benefit: re.Pattern[str]
    template: str
    need_label: str
    benefit_label: str
    criteria_label: str
    gherkin: tuple[tuple[str, re.Pattern[str]], ...]
    gherkin_template: str
    vague_words: tuple[tuple[str, str], ...]


_FRENCH = _Language(
    role=re.compile(rf"\ben tant qu(?:e\b|{_APOSTROPHE})", re.IGNORECASE),
    need=re.compile(r"\bje (?:veux|voudrais|souhaite)\b", re.IGNORECASE),
    benefit=re.compile(
        rf"\b(?:afin (?:de\b|d{_APOSTROPHE}|que\b)|pour\b)", re.IGNORECASE
    ),
    template="« En tant que…, je veux…, afin de… »",
    need_label="« je veux… »",
    benefit_label="« afin de… »",
    criteria_label="« Critères d'acceptation »",
    gherkin=(
        ("« Étant donné »", re.compile(r"\b[ée]tant donn[ée]e?s?\b", re.IGNORECASE)),
        (
            "« Quand »",
            re.compile(rf"\b(?:quand\b|lorsqu(?:e\b|{_APOSTROPHE}))", re.IGNORECASE),
        ),
        ("« Alors »", re.compile(r"\balors\b", re.IGNORECASE)),
    ),
    gherkin_template="« Étant donné…, quand…, alors… »",
    vague_words=(
        ("rapide", "rapides?|rapidement"),
        ("facile", "faciles?|facilement"),
        ("simple", "simples?|simplement"),
        ("intuitif", "intuitif|intuitive|intuitifs|intuitives|intuitivement"),
        ("convivial", "convivial|conviviale|conviviaux|conviviales"),
        ("ergonomique", "ergonomiques?"),
        ("efficace", "efficaces?|efficacement"),
        ("performant", "performante?s?"),
        ("optimal", "optimal|optimale|optimaux|optimales"),
        ("fluide", "fluides?"),
        ("moderne", "modernes?"),
        ("flexible", "flexibles?"),
        ("robuste", "robustes?"),
        ("user-friendly", "user-friendly"),
        ("si possible", "si possible"),
        ("etc.", r"etc\.?"),
    ),
)
_ENGLISH = _Language(
    role=re.compile(r"\bas (?:an?|the)\b", re.IGNORECASE),
    need=re.compile(
        rf"\bI(?: want| need| would like|{_APOSTROPHE}d like)\b", re.IGNORECASE
    ),
    benefit=re.compile(r"\b(?:so that|in order to|so (?:I|we) can)\b", re.IGNORECASE),
    template="« As a…, I want…, so that… »",
    need_label="« I want… »",
    benefit_label="« so that… »",
    criteria_label="« Acceptance criteria »",
    gherkin=(
        ("« Given »", re.compile(r"\bgiven\b", re.IGNORECASE)),
        ("« When »", re.compile(r"\bwhen\b", re.IGNORECASE)),
        ("« Then »", re.compile(r"\bthen\b", re.IGNORECASE)),
    ),
    gherkin_template="« Given…, when…, then… »",
    vague_words=(
        ("fast", "fast|faster|fastest"),
        ("quick", "quick|quicker|quickest|quickly"),
        ("easy", "easy|easier|easiest|easily"),
        ("simple", "simple|simpler|simplest|simply"),
        ("intuitive", "intuitive|intuitively"),
        ("user-friendly", "user[- ]friendly"),
        ("efficient", "efficient|efficiently"),
        ("optimal", "optimal|optimally"),
        ("smooth", "smooth|smoother|smoothly"),
        ("seamless", "seamless|seamlessly"),
        ("modern", "modern"),
        ("flexible", "flexible"),
        ("robust", "robust"),
        ("if possible", "if possible"),
        ("as soon as possible", "as soon as possible"),
        ("and so on", "and so on"),
        ("etc.", r"etc\.?"),
    ),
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


def _language(story: Story) -> _Language:
    """Langue de la story, déduite de sa description (français par défaut)."""
    statement, _ = _statement(story)
    if _FRENCH.role.search(statement) or _FRENCH.need.search(statement):
        return _FRENCH
    if _ENGLISH.role.search(statement) or _ENGLISH.need.search(statement):
        return _ENGLISH
    return _FRENCH


def _languages(story: Story) -> tuple[_Language, _Language]:
    """Langue de la story, suivie de l'autre."""
    main = _language(story)
    return main, _ENGLISH if main is _FRENCH else _FRENCH


def format_rule(story: Story) -> Iterator[Diagnostic]:
    """La story suit « En tant que…, je veux…, afin de… », ou sa forme anglaise."""
    statement, line = _statement(story)
    if not statement:
        yield Diagnostic(
            "format", Severity.ERROR, "la story n'a pas de description", line
        )
        return
    language = _language(story)
    role = language.role.search(statement)
    if not role:
        yield Diagnostic(
            "format",
            Severity.ERROR,
            f"la story ne suit pas {language.template}",
            line,
        )
        return
    need = language.need.search(statement, role.end())
    if not need:
        yield Diagnostic(
            "format",
            Severity.ERROR,
            f"le besoin ({language.need_label}) est absent",
            line,
        )
        return
    if not language.benefit.search(statement, need.end()):
        yield Diagnostic(
            "format",
            Severity.WARNING,
            f"le bénéfice ({language.benefit_label}) est absent",
            line,
        )


_CRITERIA_HEADING = re.compile(
    rf"^#{{3,6}}\s+(?:crit[eè]res?\s+d(?:e\s+|{_APOSTROPHE})acceptation"
    r"|acceptance\s+criteri(?:a|on))\b",
    re.IGNORECASE,
)


def acceptance_criteria_rule(story: Story) -> Iterator[Diagnostic]:
    """La story a une section « Critères d'acceptation » non vide."""
    label = _language(story).criteria_label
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
            f"la section {label} est vide",
            heading_line,
        )
        return
    yield Diagnostic(
        "acceptance-criteria",
        Severity.ERROR,
        f"aucune section {label}",
        story.line,
    )


_LIST_ITEM = re.compile(r"^(?:[-*+]|\d+[.)])\s+")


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


def _gherkin_steps(criterion: str, language: _Language) -> int:
    """Nombre d'étapes Gherkin trouvées dans l'ordre (3 : critère complet)."""
    position = 0
    for count, (_, pattern) in enumerate(language.gherkin):
        match = pattern.search(criterion, position)
        if not match:
            return count
        position = match.end()
    return len(language.gherkin)


def gherkin_rule(story: Story) -> Iterator[Diagnostic]:
    """Chaque critère suit « Étant donné…, quand…, alors… », dans cet ordre.

    Un critère peut être en anglais (« Given…, when…, then… ») quelle que soit
    la langue de la story, mais sans mélanger les deux dans un même critère.
    """
    main, other = _languages(story)
    for criterion, line in _criteria(story):
        # À égalité, max() garde la première langue : celle de la story.
        language = max((main, other), key=lambda lang: _gherkin_steps(criterion, lang))
        steps = _gherkin_steps(criterion, language)
        if steps == len(language.gherkin):
            continue
        missing, _ = language.gherkin[steps]
        yield Diagnostic(
            "gherkin",
            Severity.WARNING,
            f"le critère ne suit pas {language.gherkin_template} "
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


@lru_cache
def _vague_terms(
    main: _Language, other: _Language
) -> tuple[re.Pattern[str], list[str]]:
    """Motif qui repère les termes flous des deux langues, et le nom de chacun.

    Le groupe ``w<i>`` correspond au i-ème nom. Un mot commun aux deux langues
    (« intuitive ») est nommé dans la langue de la story, cherchée en premier.
    """
    terms = main.vague_words + other.vague_words
    groups = "|".join(f"(?P<w{i}>{pattern})" for i, (_, pattern) in enumerate(terms))
    return (
        re.compile(rf"(?<![\w-])(?:{groups})(?![\w-])", re.IGNORECASE),
        [name for name, _ in terms],
    )


def vague_words_rule(story: Story) -> Iterator[Diagnostic]:
    """Signale les termes flous (rapide, facile, fast…) qu'on ne peut pas tester.

    Les deux langues sont toujours cherchées : une story en français peut avoir
    des critères en anglais, et inversement.
    """
    pattern, names = _vague_terms(*_languages(story))
    in_code = False
    for offset, raw in enumerate(story.body, start=1):
        text = raw.strip()
        if text.startswith("```"):
            in_code = not in_code
            continue
        if in_code or text.startswith("#"):
            continue
        found: list[str] = []
        for match in pattern.finditer(text):
            name = names[int(match.lastgroup[1:])]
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

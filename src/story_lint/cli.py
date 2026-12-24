"""Point d'entrée en ligne de commande."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .config import CONFIG_NAME, ConfigError, load_config
from .diagnostics import Severity, check, summary
from .html_report import FileResult, render_html
from .parser import parse_file
from .rules import BACKLOG_RULES, RULES


def main(argv: list[str] | None = None) -> int:
    """Analyse les fichiers et renvoie le code de sortie.

    0 : aucun problème bloquant ; 1 : au moins une erreur (ou un avertissement
    avec ``--strict``) ; 2 : fichier illisible ou
    configuration invalide.
    """
    parser = argparse.ArgumentParser(
        prog="story-lint",
        description="Vérifie la qualité des User Stories d'un fichier Markdown.",
    )
    parser.add_argument("files", nargs="+", help="fichiers Markdown à analyser")
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="échoue aussi sur les avertissements, pas seulement sur les erreurs",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json", "html"),
        default="text",
        help="format de sortie : texte lisible (défaut), JSON pour les outils ou page HTML",
    )
    parser.add_argument(
        "--config",
        metavar="FICHIER",
        help=f"fichier de configuration (défaut : {CONFIG_NAME} du dossier courant)",
    )
    args = parser.parse_args(argv)

    try:
        config = load_config(args.config, [*RULES, *BACKLOG_RULES])
    except ConfigError as error:
        print(error, file=sys.stderr)
        return 2
    rules = [rule for name, rule in RULES.items() if config.is_enabled(name)]
    backlog_rules = [
        rule for name, rule in BACKLOG_RULES.items() if config.is_enabled(name)
    ]

    failing = {Severity.ERROR}
    if args.strict:
        failing.add(Severity.WARNING)
    status = 0
    results: list[FileResult] = []
    for path in args.files:
        try:
            stories = parse_file(path)
        except OSError as error:
            print(
                f"{path}: impossible de lire le fichier ({error.strerror})",
                file=sys.stderr,
            )
            return 2
        diagnostics = config.apply_severities(check(stories, rules, backlog_rules))
        if any(d.severity in failing for d in diagnostics):
            status = 1
        if args.format != "text":
            results.append(FileResult(path, stories, diagnostics))
            continue
        for diagnostic in diagnostics:
            print(diagnostic.format(path))
        print(
            f"{path}: {len(stories)} User Story(s) analysée(s), {summary(diagnostics)}"
        )
    if args.format == "json":
        report = {"files": [_file_report(result) for result in results]}
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif args.format == "html":
        print(render_html(results))
    return status


def _file_report(result: FileResult) -> dict:
    """Résultat d'un fichier pour la sortie JSON."""
    counts = {severity.name.lower(): 0 for severity in Severity}
    for diagnostic in result.diagnostics:
        counts[diagnostic.severity.name.lower()] += 1
    return {
        "path": result.path,
        "stories": len(result.stories),
        "summary": counts,
        "diagnostics": [d.to_dict() for d in result.diagnostics],
    }


if __name__ == "__main__":
    raise SystemExit(main())

"""Point d'entrée en ligne de commande."""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .diagnostics import Severity, check, summary
from .parser import parse_file
from .rules import BACKLOG_RULES, RULES


def main(argv: list[str] | None = None) -> int:
    """Analyse les fichiers et renvoie le code de sortie.

    0 : aucun problème bloquant ; 1 : au moins une erreur (ou un avertissement
    avec ``--strict``) ; 2 : fichier illisible.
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
    args = parser.parse_args(argv)

    failing = {Severity.ERROR}
    if args.strict:
        failing.add(Severity.WARNING)
    status = 0
    for path in args.files:
        try:
            stories = parse_file(path)
        except OSError as error:
            print(
                f"{path}: impossible de lire le fichier ({error.strerror})",
                file=sys.stderr,
            )
            return 2
        diagnostics = check(stories, RULES, BACKLOG_RULES)
        if any(d.severity in failing for d in diagnostics):
            status = 1
        for diagnostic in diagnostics:
            print(diagnostic.format(path))
        print(
            f"{path}: {len(stories)} User Story(s) analysée(s), {summary(diagnostics)}"
        )
    return status


if __name__ == "__main__":
    raise SystemExit(main())

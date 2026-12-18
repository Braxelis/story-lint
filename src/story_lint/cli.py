"""Point d'entrée en ligne de commande."""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .diagnostics import check, summary
from .parser import parse_file
from .rules import BACKLOG_RULES, RULES


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="story-lint",
        description="Vérifie la qualité des User Stories d'un fichier Markdown.",
    )
    parser.add_argument("files", nargs="+", help="fichiers Markdown à analyser")
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    args = parser.parse_args(argv)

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
        for diagnostic in diagnostics:
            print(diagnostic.format(path))
        print(
            f"{path}: {len(stories)} User Story(s) analysée(s), {summary(diagnostics)}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

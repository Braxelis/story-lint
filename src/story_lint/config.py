"""Lecture du fichier de configuration ``.story-lint.toml``."""

from __future__ import annotations

import sys
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path

from .diagnostics import Diagnostic, Severity

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

CONFIG_NAME = ".story-lint.toml"

_SEVERITIES = {severity.name.lower(): severity for severity in Severity}


class ConfigError(Exception):
    """Configuration illisible ou invalide."""


@dataclass(frozen=True)
class Config:
    """Réglages du projet. Sans fichier, toutes les règles sont actives."""

    disabled: frozenset[str] = frozenset()
    severities: Mapping[str, Severity] = field(default_factory=dict)

    def is_enabled(self, rule: str) -> bool:
        return rule not in self.disabled

    def apply_severities(self, diagnostics: Iterable[Diagnostic]) -> list[Diagnostic]:
        """Remplace la gravité des problèmes dont la règle a un niveau imposé."""
        return [
            replace(d, severity=self.severities.get(d.rule, d.severity))
            for d in diagnostics
        ]


def load_config(path: str | None, known_rules: Collection[str]) -> Config:
    """Charge ``path``, ou ``.story-lint.toml`` du dossier courant s'il existe.

    Une clé ou une règle inconnue est refusée : une faute de frappe laisserait
    sinon une règle active (ou inactive) sans que personne ne le voie.
    """
    source = Path(path or CONFIG_NAME)
    if path is None and not source.exists():
        return Config()
    try:
        data = tomllib.loads(source.read_text(encoding="utf-8"))
    except OSError as error:
        raise ConfigError(
            f"{source}: impossible de lire la configuration ({error.strerror})"
        ) from error
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise ConfigError(f"{source}: TOML invalide ({error})") from error

    for key in data:
        if key != "rules":
            raise ConfigError(f"{source}: clé inconnue « {key} » (attendu : [rules])")
    rules = data.get("rules", {})
    if not isinstance(rules, dict):
        raise ConfigError(f"{source}: « rules » doit être une section [rules]")
    disabled: set[str] = set()
    severities: dict[str, Severity] = {}
    for name, value in rules.items():
        if name not in known_rules:
            raise ConfigError(
                f"{source}: règle inconnue « {name} » "
                f"(règles disponibles : {', '.join(known_rules)})"
            )
        if value is False:
            disabled.add(name)
        elif isinstance(value, str) and value in _SEVERITIES:
            severities[name] = _SEVERITIES[value]
        elif value is not True:
            levels = ", ".join(f'"{level}"' for level in _SEVERITIES)
            raise ConfigError(
                f"{source}: la règle « {name} » attend true, false ou un niveau ({levels})"
            )
    return Config(frozenset(disabled), severities)

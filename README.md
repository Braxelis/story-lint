# story-lint

Un outil en ligne de commande qui vérifie les User Stories écrites en Markdown.

Je suis Product Owner, et je vois souvent les mêmes défauts arriver en affinage : pas de critères d'acceptation, un besoin flou, une story trop grosse pour tenir dans un sprint. `story-lint` les signale avant, un peu comme un linter sur du code.

## Installation

```bash
pip install -e ".[dev]"
```

## Utilisation

```bash
story-lint examples/backlog.md
```

Format attendu : chaque User Story commence par un titre de niveau 2 (`## US-001 Titre`).

Chaque problème est affiché sur une ligne, avec le fichier, la ligne, la gravité et la règle concernée :

```text
examples/backlog.md:10: erreur [acceptance-criteria] aucune section « Critères d'acceptation »
examples/backlog.md:11: erreur [format] la story ne suit pas « En tant que…, je veux…, afin de… »
examples/backlog.md: 2 User Story(s) analysée(s), 2 erreur(s)
```

## Règles

| Règle | Gravité | Ce qui est vérifié |
| --- | --- | --- |
| `format` | erreur / avertissement | La description suit « En tant que…, je veux…, afin de… ». Le bénéfice manquant est un avertissement. |
| `acceptance-criteria` | erreur / avertissement | La story a une section `### Critères d'acceptation`. Une section vide est un avertissement. |

D'autres règles arrivent au fil de la feuille de route.

## Avancement

Le projet avance par petites étapes, listées dans [ROADMAP.md](ROADMAP.md).

## Tests

```bash
pytest
```

## Licence

MIT, Bryan TOUKAM

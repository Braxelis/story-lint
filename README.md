# story-lint

Un outil en ligne de commande qui vérifie la qualité des **User Stories** écrites en Markdown.

Je suis Product Owner. Des User Stories mal rédigées coûtent cher : critères d'acceptation absents, besoin flou, stories trop grosses pour un sprint. `story-lint` repère ces problèmes avant qu'ils n'arrivent en affinage, comme un linter le fait pour du code.

## Installation

```bash
pip install -e ".[dev]"
```

## Utilisation

```bash
story-lint examples/backlog.md
```

Format attendu : chaque User Story commence par un titre de niveau 2 (`## US-001 Titre`).

## Avancement

Le projet avance par petits incréments, voir [ROADMAP.md](ROADMAP.md).

## Tests

```bash
pytest
```

## Licence

MIT, Bryan TOUKAM

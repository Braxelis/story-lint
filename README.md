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

## Avancement

Le projet avance par petites étapes, listées dans [ROADMAP.md](ROADMAP.md).

## Tests

```bash
pytest
```

## Licence

MIT, Bryan TOUKAM

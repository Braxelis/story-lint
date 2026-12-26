# story-lint

[![CI](https://github.com/Braxelis/story-lint/actions/workflows/ci.yml/badge.svg)](https://github.com/Braxelis/story-lint/actions/workflows/ci.yml)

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

Les stories peuvent être écrites en français ou en anglais (voir [Stories en anglais](#stories-en-anglais)).

Chaque problème est affiché sur une ligne, avec le fichier, la ligne, la gravité et la règle concernée :

```text
examples/backlog.md:9: avertissement [gherkin] le critère ne suit pas « Étant donné…, quand…, alors… » (« Étant donné » absent ou mal placé)
examples/backlog.md:9: avertissement [vague-words] terme(s) flou(s) « rapide » : précisez une valeur mesurable
examples/backlog.md:11: erreur [acceptance-criteria] aucune section « Critères d'acceptation »
examples/backlog.md:12: erreur [format] la story ne suit pas « En tant que…, je veux…, afin de… »
examples/backlog.md: 2 User Story(s) analysée(s), 2 erreur(s), 2 avertissement(s)
```

### Code de sortie

`story-lint` peut bloquer une CI ou un hook quand le backlog contient des erreurs :

| Code | Signification |
| --- | --- |
| `0` | aucune erreur (les avertissements et les infos ne bloquent pas) |
| `1` | au moins une erreur, ou au moins un avertissement avec `--strict` |
| `2` | un fichier n'a pas pu être lu, ou la configuration est invalide |

```bash
story-lint --strict docs/backlog.md
```

Tous les fichiers sont analysés avant de rendre le code de sortie.

### Sortie JSON

Pour brancher `story-lint` sur un autre outil (tableau de bord, bot de revue…), `--format json` produit un seul document JSON sur la sortie standard. Le code de sortie reste le même qu'en mode texte.

```bash
story-lint --format json examples/backlog.md
```

```json
{
  "files": [
    {
      "path": "examples/backlog.md",
      "stories": 2,
      "summary": { "error": 2, "warning": 2, "info": 0 },
      "diagnostics": [
        {
          "line": 11,
          "severity": "error",
          "rule": "acceptance-criteria",
          "message": "aucune section « Critères d'acceptation »"
        }
      ]
    }
  ]
}
```

`severity` vaut `error`, `warning` ou `info`, des codes stables à utiliser dans les scripts.

### Rapport HTML

Pour partager l'état du backlog avec l'équipe, `--format html` produit une page autonome (aucun script, aucune ressource externe), lisible en thème clair ou sombre. Les problèmes y sont regroupés par User Story. Le code de sortie ne change pas.

```bash
story-lint --format html examples/backlog.md > rapport.html
```

## Règles

| Règle | Gravité | Ce qui est vérifié |
| --- | --- | --- |
| `title` | erreur / avertissement / info | Le titre commence par un identifiant (`US-123`, `[US-123]`, `PROJ-42 :`…) suivi d'un libellé. Un libellé absent ou trop court est un avertissement, un identifiant en minuscules une simple info. |
| `format` | erreur / avertissement | La description suit « En tant que…, je veux…, afin de… ». Le bénéfice manquant est un avertissement. |
| `acceptance-criteria` | erreur / avertissement | La story a une section `### Critères d'acceptation`. Une section vide est un avertissement. |
| `gherkin` | avertissement | Chaque critère d'acceptation suit « Étant donné…, quand…, alors… », dans cet ordre. Un élément de liste, ou un paragraphe sans puce, compte pour un critère. |
| `size` | avertissement / info | La story n'est pas trop grosse : description de 50 mots au plus, 7 critères d'acceptation au plus (avertissements), 40 lignes non vides au plus (info). Au-delà, elle porte souvent plusieurs besoins et gagne à être découpée. |
| `vague-words` | avertissement | Aucun terme flou qu'on ne peut pas tester : rapide, facile, simple, intuitif, convivial, ergonomique, efficace, performant, optimal, fluide, moderne, flexible, robuste, user-friendly, « si possible », « etc. », et leurs [équivalents anglais](#stories-en-anglais). Les titres et les blocs de code sont ignorés. |
| `duplicate-id` | erreur | Chaque identifiant (`US-123`) n'apparaît qu'une fois dans le fichier, sans tenir compte de la casse ni des crochets. Chaque reprise est signalée avec la ligne de la première occurrence. |

D'autres règles arrivent au fil de la feuille de route.

### Stories en anglais

La langue est reconnue story par story, sans réglage : un même fichier peut mélanger des stories en français et en anglais.

```markdown
## US-010 Export the backlog
As a Product Owner, I want to export the backlog so that I can share it.

### Acceptance criteria
- Given a filtered backlog, when I click "Export", then I download a CSV file.
```

- `format` accepte « As a / an / the… », « I want / I need / I would like… » et « so that / in order to / so I can… ».
- `acceptance-criteria` reconnaît la section `### Acceptance criteria`.
- `gherkin` accepte « Given…, when…, then… », y compris dans une story en français.

Les messages restent en français, mais citent la tournure anglaise attendue.

`vague-words` cherche aussi les termes flous anglais : fast, quick, easy, simple, intuitive, user-friendly, efficient, optimal, smooth, seamless, modern, flexible, robust, « if possible », « as soon as possible », « and so on », « etc. », ainsi que leurs formes dérivées (faster, easily…). Les deux listes s'appliquent à toutes les stories, ce qui couvre aussi des critères en anglais dans une story en français.

### Activer ou désactiver des règles

Toutes les règles sont actives par défaut. Pour en couper certaines, ajoutez un fichier `.story-lint.toml` dans le dossier d'où vous lancez la commande :

```toml
[rules]
gherkin = false      # l'équipe n'écrit pas ses critères en Gherkin
vague-words = false
```

### Changer la gravité d'une règle

À la place de `true` ou `false`, une règle accepte un niveau : `"error"`, `"warning"` ou `"info"`. Il s'applique à tous les problèmes signalés par cette règle, dans toutes les sorties, et compte pour le code de sortie :

```toml
[rules]
gherkin = "error"               # un critère mal formé bloque la CI
acceptance-criteria = "warning" # signalé, mais non bloquant
size = "info"
```

Avec `true`, ou sans réglage, chaque règle garde la gravité indiquée dans le tableau ci-dessus.

### Choisir le fichier de configuration

`--config` permet d'utiliser un autre fichier :

```bash
story-lint --config config/story-lint.toml docs/backlog.md
```

Un nom de règle ou un niveau inconnu est refusé avec le code de sortie `2`, pour qu'une faute de frappe ne passe pas inaperçue.

## Avancement

Le projet avance par petites étapes, listées dans [ROADMAP.md](ROADMAP.md).

## Tests

```bash
pytest
ruff check . && ruff format --check .
```

À chaque push et pull request, GitHub Actions lance le lint, puis les tests sur Python 3.10, 3.11, 3.12 et 3.13, et vérifie que l'exemple renvoie bien le code de sortie 1.

## Licence

MIT, Bryan TOUKAM

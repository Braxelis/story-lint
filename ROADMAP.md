# Feuille de route

Chaque étape doit pouvoir être livrée seule, avec son code, ses tests et la doc si besoin.

- [x] Squelette du projet et lecture des User Stories depuis un fichier Markdown
- [x] Modèle de diagnostic (règle, niveau, message, ligne) et affichage des problèmes
- [x] Règle `format` : la story suit « En tant que…, je veux…, afin de… »
- [x] Règle `acceptance-criteria` : présence d'une section de critères d'acceptation
- [x] Règle `gherkin` : critères au format Étant donné / Quand / Alors
- [x] Règle `title` : titre avec identifiant (US-123) et libellé
- [x] Règle `size` : alerte si la story est trop longue, ce qui veut souvent dire qu'il faut la découper
- [x] Règle `vague-words` : détecte les termes flous (rapide, facile, etc.)
- [x] Règle `duplicate-id` : identifiants de stories uniques
- [x] Code de sortie non nul en cas d'erreur, pour l'utiliser en CI
- [x] CI GitHub Actions (tests sur Python 3.10 à 3.13)
- [x] Option `--format json`
- [x] Rapport HTML
- [x] Fichier de configuration `.story-lint.toml` (activer ou désactiver des règles)
- [x] Niveaux de sévérité configurables
- [x] Support des stories en anglais (« As a…, I want…, so that… », « Given / When / Then »)
- [ ] Règle `vague-words` : termes flous en anglais (fast, easy, etc.)
- [ ] Analyse d'un dossier entier
- [ ] Score de qualité global du backlog
- [ ] Hook pre-commit
- [ ] Action GitHub réutilisable pour d'autres dépôts
- [ ] Badge et capture du rapport dans le README
- [ ] Documentation de chaque règle
- [ ] Publication sur PyPI (workflow de release)

# Feuille de route

Chaque étape doit pouvoir être livrée seule, avec son code, ses tests et la doc si besoin.

- [x] Squelette du projet et lecture des User Stories depuis un fichier Markdown
- [ ] Modèle de diagnostic (règle, niveau, message, ligne) et affichage des problèmes
- [ ] Règle `format` : la story suit « En tant que…, je veux…, afin de… »
- [ ] Règle `acceptance-criteria` : présence d'une section de critères d'acceptation
- [ ] Règle `gherkin` : critères au format Étant donné / Quand / Alors
- [ ] Règle `title` : titre avec identifiant (US-123) et libellé
- [ ] Règle `size` : alerte si la story est trop longue, ce qui veut souvent dire qu'il faut la découper
- [ ] Règle `vague-words` : détecte les termes flous (rapide, facile, etc.)
- [ ] Règle `duplicate-id` : identifiants de stories uniques
- [ ] Code de sortie non nul en cas d'erreur, pour l'utiliser en CI
- [ ] CI GitHub Actions (tests sur Python 3.10 à 3.13)
- [ ] Option `--format json`
- [ ] Rapport HTML
- [ ] Fichier de configuration `.story-lint.toml` (activer ou désactiver des règles)
- [ ] Niveaux de sévérité configurables
- [ ] Support des stories en anglais (« As a…, I want…, so that… »)
- [ ] Analyse d'un dossier entier
- [ ] Score de qualité global du backlog
- [ ] Hook pre-commit
- [ ] Action GitHub réutilisable pour d'autres dépôts
- [ ] Badge et capture du rapport dans le README
- [ ] Documentation de chaque règle
- [ ] Publication sur PyPI (workflow de release)

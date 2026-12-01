---
title: "Publier un site statique avec GitHub Actions et GitHub Pages"
type: article
author: Simon-grd
date: 2026-11-24
category: automatisation
tags: [github-actions, ci-cd, github-pages]
summary: "Comment nous avons automatisé la génération et la publication d'Aurdinater à chaque fusion sur la branche principale."
---

## Contexte

Aurdinater est un site **statique** : aucune base de données, aucun serveur applicatif. Les contenus sont des fichiers Markdown versionnés dans Git et chaque contribution arrive par une pull request. Il nous fallait donc un moyen de régénérer et de republier le site automatiquement, sans intervention humaine, dès qu'une contribution est acceptée.

## Les options envisagées

Nous avons comparé trois approches :

1. **Générer en local et committer le HTML** : simple, mais chaque contributeur devrait installer l'outillage et l'historique se remplirait de fichiers générés difficiles à relire.
2. **Un serveur d'intégration continue dédié** (Jenkins) : très souple, mais il faut l'héberger, le sécuriser et le maintenir.
3. **La CI intégrée au dépôt** (GitHub Actions) : gratuite pour un dépôt public, configurée par un simple fichier YAML versionné avec le code, et directement reliée à GitHub Pages.

La troisième option s'est imposée : c'est de l'*Infrastructure as Code* au sens strict, puisque toute la chaîne de publication est décrite dans le dépôt.

## La solution retenue

Le workflow se déclenche à chaque `push` sur `main`. Il prépare un environnement Python, installe les dépendances figées dans `requirements.txt`, exécute les tests, génère le site dans le répertoire `public/`, puis pousse ce répertoire sur la branche `gh-pages` servie par GitHub Pages.

```yaml
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: python scripts/build.py
```

Deux détails nous ont fait gagner du temps : activer le **cache pip** de `setup-python`, qui divise par deux la durée d'installation, et limiter les droits du jeton `GITHUB_TOKEN` au strict nécessaire avec la clé `permissions`.

## Résultats

Une contribution fusionnée est en ligne en moins de deux minutes. Les pull requests sont validées par un second workflow qui génère le site sans le publier : une contribution qui casserait la génération ne peut donc pas atteindre la branche principale.

## Ce que nous ferions différemment

Nous aurions dû écrire les tests du générateur dès le départ : les premiers problèmes d'encodage des caractères accentués ne sont apparus qu'en CI, sur un environnement Linux différent de nos postes Windows.

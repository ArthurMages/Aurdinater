---
title: "Titre qui raconte la panne en une phrase"
type: autopsie
author: votre-login-github
date: 2026-12-01
cause: configuration
severite: 2
duree: 45
tags: [tag1, tag2]
summary: "Une ou deux phrases : ce qui est tombé, pourquoi, et la leçon principale."
temoins: []
---

## Contexte

L'architecture concernée (sans nom d'entreprise), ce qui se passait ce jour-là.

## Chronologie

- **HH:MM** – premier symptôme détecté (par qui ou quoi : alerte, client, collègue)
- **HH:MM** – première hypothèse et action
- **HH:MM** – fausse piste éventuelle
- **HH:MM** – cause identifiée
- **HH:MM** – retour à la normale

## Impact

Durée d'indisponibilité, services et utilisateurs touchés, données perdues ou non.

## Cause racine

Le mécanisme exact, expliqué sans désigner de coupable. Pourquoi les protections existantes n'ont pas suffi ?

```bash
# commande ou configuration en cause, anonymisée
```

## Ce qui nous a sauvés

Ce qui a bien fonctionné : supervision, sauvegarde, procédure, réflexe.

## Actions correctives

1. Action immédiate.
2. Action de fond (automatisation, supervision, test).

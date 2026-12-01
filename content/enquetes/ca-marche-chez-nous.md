---
title: "« Mais ça marche chez nous ! »"
type: enquete
author: ArthurMages
date: 2026-11-30
cause: dns
difficulte: 1
tags: [dns, migration]
summary: "La migration est terminée, tous les tests de l'équipe passent, mais le support croule sous les appels. Qui a raison ?"
source: 2026-11-24-ttl-dns-migration
---

## Le dossier

Une application vient d'être migrée vers un nouvel hébergeur. L'ancien serveur a été éteint une heure après la bascule. Depuis l'open space, tout fonctionne : l'équipe ouvre l'application sans problème. Mais le support reçoit des dizaines d'appels de clients qui obtiennent « Impossible de se connecter ».

## Indice 1 – Depuis le poste de l'équipe

```text
$ dig +short app.example.org
203.0.113.40
```

## Indice 2 – Depuis un résolveur public

```text
$ dig +noall +answer app.example.org @198.51.100.53
app.example.org.  71832  IN  A  198.51.100.20
```

## Indice 3 – L'enregistrement avant la migration

```text
app.example.org.  86400  IN  A  198.51.100.20
```

## Solution

Les clients interrogent des résolveurs qui ont mis en cache l'**ancienne** adresse avant la bascule. Le TTL de l'enregistrement était de 86 400 secondes : ce cache peut durer jusqu'à 24 heures (71 832 secondes restantes dans l'indice 2). Le poste de l'équipe, lui, interroge un résolveur sans cache et obtient la nouvelle adresse.

Il fallait abaisser le TTL bien avant la migration et ne pas éteindre l'ancien serveur avant l'expiration des caches.

---
title: "Le TTL de 86 400 secondes qui a transformé une migration en journée blanche"
type: autopsie
author: Simon-grd
date: 2026-11-24
cause: dns
severite: 2
duree: 52
tags: [dns, migration, ttl, cache]
summary: "Une migration d'hébergement préparée au millimètre, sauf un détail : le TTL des enregistrements DNS, resté à 24 heures."
temoins: [ArthurMages]
---

## Contexte

Une application web migrée d'un hébergeur vers un autre. Le plan prévoyait de copier les données, de basculer l'enregistrement DNS `A` vers la nouvelle adresse, puis d'éteindre l'ancien serveur une heure après. Tout avait été répété en préproduction, où les enregistrements DNS avaient un TTL de 300 secondes.

## Chronologie

- **09:00** – bascule de l'enregistrement `A` de `app.example.org` vers `203.0.113.40`.
- **09:05** – les tests depuis le poste de l'équipe montrent le nouveau serveur : la migration semble réussie.
- **10:00** – extinction de l'ancien serveur, comme prévu.
- **10:04** – le support signale que de nombreux clients obtiennent une erreur de connexion.
- **10:20** – `dig` depuis plusieurs résolveurs publics renvoie encore l'**ancienne** adresse, avec un TTL restant de plusieurs heures.
- **10:35** – décision de rallumer l'ancien serveur en mode proxy vers le nouveau.
- **10:56** – service rétabli pour tous les clients.

## Impact

Environ un tiers des utilisateurs sans accès pendant 52 minutes. Aucune perte de données, mais l'ancien serveur a dû rester allumé une journée de plus.

## Cause racine

En production, l'enregistrement avait un TTL de **86 400 secondes** (24 heures), contre 300 en préproduction. Les résolveurs qui avaient interrogé le nom juste avant la bascule ont gardé l'ancienne adresse en cache jusqu'à 24 heures. Le poste de l'équipe utilisait un résolveur dont le cache venait d'être vidé, ce qui a donné une fausse impression de succès.

```bash
dig +noall +answer app.example.org @192.0.2.53
app.example.org.  71832  IN  A  198.51.100.20
```

## Ce qui nous a sauvés

L'ancien serveur avait été éteint, pas supprimé. Le rallumer en proxy a pris quinze minutes.

## Actions correctives

1. Ajouter à la procédure de migration : abaisser le TTL à 300 secondes au moins 48 heures avant la bascule.
2. Vérifier la propagation depuis plusieurs résolveurs publics, pas seulement depuis le réseau de l'équipe.
3. Ne jamais éteindre l'ancienne cible avant l'expiration de l'ancien TTL.

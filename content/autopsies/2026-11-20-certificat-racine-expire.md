---
title: "Le 31 décembre à 23 h 58, le certificat de la CA interne a expiré"
type: autopsie
author: ArthurMages
date: 2026-11-20
cause: certificat
severite: 1
duree: 252
tags: [pki, mtls, kubernetes, astreinte]
summary: "Une autorité de certification interne oubliée, des dizaines de microservices en mTLS et un réveillon passé en salle de crise."
temoins: [Simon-grd]
---

## Contexte

Une plateforme d'une quarantaine de microservices sur Kubernetes. Les échanges entre services sont chiffrés et authentifiés en **mTLS** grâce à des certificats émis par une autorité de certification (CA) intermédiaire interne. Les certificats des services sont renouvelés automatiquement toutes les 24 heures. La CA intermédiaire, elle, avait été créée à la main trois ans plus tôt, pour trois ans.

## Chronologie

- **23:58** – premières erreurs `x509: certificate has expired or is not yet valid` dans les journaux de la passerelle d'API.
- **00:03** – l'alerte « taux d'erreurs 5xx » se déclenche ; l'astreinte est appelée.
- **00:07** – première hypothèse : une panne réseau entre les nœuds, car toutes les communications internes échouent en même temps.
- **00:40** – le réseau est mis hors de cause ; le message d'erreur est enfin lu en entier.
- **01:30** – cause identifiée : ce sont les certificats des services qui sont valides, mais la **CA intermédiaire** qui les signe a expiré.
- **02:45** – une nouvelle CA intermédiaire est générée et distribuée.
- **04:10** – tous les services ont redémarré avec des certificats signés par la nouvelle CA ; retour à la normale.

## Impact

Indisponibilité totale du service pendant 4 h 12, en pleine nuit du Nouvel An. Aucune perte de données.

## Cause racine

La rotation automatique couvrait les certificats « feuilles » mais pas la CA intermédiaire. Sa date d'expiration n'était inscrite nulle part, sauf dans le certificat lui-même. Aucune supervision ne surveillait les dates d'expiration de la chaîne complète.

```bash
openssl x509 -in ca-intermediaire.crt -noout -enddate
notAfter=Dec 31 22:58:00 2026 GMT
```

## Ce qui nous a sauvés

Un script de génération de CA, versionné dans un dépôt Git, était encore fonctionnel. Sans lui, il aurait fallu reconstituer la procédure de mémoire.

## Actions correctives

1. Supervision de l'expiration de **tous** les certificats de la chaîne, alerte à 30 jours.
2. Rotation automatique de la CA intermédiaire chaque année, testée en préproduction.
3. Ajout d'un test de « jour J » dans le plan de reprise : simuler l'expiration en avançant l'horloge d'un environnement de test.

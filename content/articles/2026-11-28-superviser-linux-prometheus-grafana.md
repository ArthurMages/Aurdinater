---
title: "Superviser ses serveurs Linux avec Prometheus et Grafana"
type: article
author: ArthurMages
date: 2026-11-28
category: observabilite
tags: [prometheus, grafana, node-exporter, supervision]
summary: "Mise en place d'une supervision complète d'un parc Linux en une après-midi, et les alertes qui comptent vraiment."
---

## Contexte

Notre petit parc d'une quinzaine de serveurs Linux était supervisé par des scripts maison envoyant des e-mails. Résultat : des dizaines de messages par jour, plus personne ne les lisait, et un disque plein a fini par arrêter une application pendant une nuit entière. Nous voulions des métriques historisées, des tableaux de bord lisibles et un nombre réduit d'alertes pertinentes.

## Architecture

La pile retenue est devenue un standard de fait :

- **node_exporter** sur chaque serveur expose les métriques système (CPU, mémoire, disques, réseau) sur le port 9100 ;
- **Prometheus** interroge ces points de collecte toutes les 15 secondes et stocke les séries temporelles ;
- **Alertmanager** regroupe et route les alertes ;
- **Grafana** affiche les tableaux de bord.

## Mise en place

L'installation de node_exporter se résume à un binaire et un service systemd. Côté Prometheus, la configuration minimale tient en quelques lignes :

```yaml
scrape_configs:
  - job_name: node
    static_configs:
      - targets: ["192.0.2.10:9100", "192.0.2.11:9100"]
```

Dans Grafana, nous avons importé le tableau de bord communautaire *Node Exporter Full* (identifiant 1860) plutôt que de partir de zéro : il couvre 90 % des besoins dès le premier jour.

## Les alertes qui comptent

La leçon principale de ce projet : **alerter sur les symptômes, pas sur les causes**. Nous avons volontairement limité les règles à quatre :

```yaml
- alert: DisquePresquePlein
  expr: predict_linear(node_filesystem_avail_bytes{fstype!="tmpfs"}[6h], 24*3600) < 0
  for: 30m
```

1. disque qui sera plein dans les 24 heures (prédiction linéaire, plus utile qu'un seuil fixe) ;
2. serveur injoignable depuis plus de cinq minutes ;
3. mémoire disponible sous 5 % pendant dix minutes ;
4. service systemd critique en échec.

## Résultats

Nous sommes passés d'une quarantaine d'e-mails quotidiens à une ou deux alertes par semaine, toutes actionnables. Le disque plein qui nous avait coûté une nuit aurait été anticipé avec une journée d'avance.

## Ce que nous ferions différemment

Nous aurions dû versionner dès le départ la configuration de Prometheus et les tableaux de bord Grafana dans Git, et les déployer avec Ansible : les premières modifications faites à la main ont été difficiles à reproduire sur le serveur de secours.

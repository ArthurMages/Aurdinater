---
title: "Le cluster qui redémarrait à 3 h 17"
type: enquete
author: Simon-grd
date: 2026-11-26
cause: stockage
difficulte: 3
tags: [kubernetes, cron, stockage]
summary: "Chaque nuit, à 3 h 17 précises, les pods d'un cluster Kubernetes redémarrent en cascade. Aucun déploiement, aucune alerte de charge. Pourquoi ?"
---

## Le dossier

Cluster Kubernetes de 12 nœuds, environ 300 pods. Depuis une semaine, les pods de tous les nœuds redémarrent chaque nuit entre 3 h 17 et 3 h 19. Aucun déploiement n'a lieu la nuit, la charge est minimale et les journaux applicatifs ne montrent rien d'anormal avant les arrêts.

## Indice 1 – Les événements Kubernetes

```text
$ kubectl get events -A --sort-by=.lastTimestamp | grep 03:17
03:17:02  Warning  Evicted  pod/api-7f9c  The node was low on resource: ephemeral-storage
03:17:04  Warning  Evicted  pod/web-2b1d  The node was low on resource: ephemeral-storage
```

## Indice 2 – L'espace disque d'un nœud

```text
$ df -h /var        # à 15 h
/dev/sda3   80G   41G   39G  52% /var
$ df -h /var        # relevé de la supervision à 3 h 17
/dev/sda3   80G   77G  3.0G  97% /var
```

## Indice 3 – Les tâches planifiées du nœud

```text
$ cat /etc/cron.d/*
17 3 * * *  root  /usr/local/bin/sauvegarde-etat.sh
```

## Indice 4 – Le script lancé

```text
$ head -5 /usr/local/bin/sauvegarde-etat.sh
#!/bin/sh
tar czf /var/tmp/etat-$(date +%F).tar.gz /var/lib/kubelet /var/log
```

## Solution

Une tâche planifiée ajoutée la semaine précédente archive chaque nuit, à 3 h 17, l'état du kubelet et les journaux **dans `/var/tmp`, sur la même partition que les données éphémères des pods**. Pendant la compression, l'archive grossit jusqu'à remplir la partition à plus de 95 %. Le kubelet franchit alors son seuil d'éviction `ephemeral-storage` et expulse les pods, qui redémarrent ailleurs… où le même script tourne au même moment.

La correction : écrire l'archive sur un stockage distant ou une autre partition, et supprimer les archives anciennes. La leçon : toute tâche qui écrit sur un nœud Kubernetes partage le disque avec les pods.

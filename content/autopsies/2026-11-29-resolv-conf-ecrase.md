---
title: "Le resolv.conf réécrit au redémarrage, ou comment perdre le DNS interne"
type: autopsie
author: Simon-grd
date: 2026-11-29
cause: dns
severite: 3
duree: 35
tags: [dns, linux, systemd-resolved, netplan]
summary: "Une correction manuelle de /etc/resolv.conf a tenu des mois, jusqu'au redémarrage qui l'a silencieusement effacée."
temoins: [ArthurMages]
---

## Contexte

Une flotte de machines virtuelles Linux utilisant `systemd-resolved`. Pour résoudre les noms de la zone interne, un administrateur avait, des mois plus tôt, ajouté à la main un serveur DNS dans `/etc/resolv.conf` sur une partie des machines.

## Chronologie

- **06:00** – redémarrage planifié des machines pour appliquer des mises à jour du noyau.
- **06:12** – les tâches de sauvegarde échouent : `Temporary failure in name resolution` pour les serveurs internes.
- **06:30** – l'astreinte constate que les noms publics se résolvent, mais pas les noms internes.
- **06:38** – `/etc/resolv.conf` ne contient plus que `nameserver 127.0.0.53` : la modification manuelle a disparu.
- **06:47** – la configuration DNS est ajoutée dans Netplan et appliquée ; résolution rétablie.

## Impact

Sauvegardes nocturnes et tâches d'intégration en échec pendant 35 minutes. Aucun impact pour les clients.

## Cause racine

`/etc/resolv.conf` est un lien vers un fichier **généré** par `systemd-resolved`. La modification manuelle fonctionnait tant que le fichier n'était pas régénéré ; le redémarrage l'a remplacé. La vraie source de configuration, Netplan, n'avait jamais été modifiée.

```bash
ls -l /etc/resolv.conf
/etc/resolv.conf -> ../run/systemd/resolve/stub-resolv.conf
```

## Ce qui nous a sauvés

La supervision des sauvegardes a alerté immédiatement. Sans elle, l'erreur serait passée inaperçue jusqu'au besoin d'une restauration. Le diagnostic a aussi été accéléré par `resolvectl status`, qui affiche les serveurs DNS réellement utilisés par chaque interface, là où la lecture de `/etc/resolv.conf` seule est trompeuse. Les machines qui n'avaient jamais été modifiées à la main ont continué de fonctionner, ce qui a orienté rapidement l'enquête vers une différence de configuration.

## Actions correctives

1. Configuration DNS gérée exclusivement par Netplan, déployée par Ansible.
2. Recherche et suppression de toutes les modifications manuelles de fichiers générés.
3. Test de résolution d'un nom interne ajouté aux vérifications post-redémarrage.

---
title: "Inodes épuisés : le disque était « vide » à 40 %"
type: autopsie
author: ArthurMages
date: 2026-11-27
cause: stockage
severite: 3
duree: 18
tags: [linux, inodes, php, sessions]
summary: "« No space left on device » alors que df affiche 60 % d'espace libre : des millions de fichiers de session minuscules avaient consommé tous les inodes."
temoins: []
---

## Contexte

Un serveur Linux hébergeant une application PHP. Les sessions des utilisateurs sont stockées sous forme de petits fichiers dans `/var/lib/php/sessions`. Le nettoyage des sessions expirées repose sur une tâche planifiée fournie par la distribution.

## Chronologie

- **14:02** – l'application renvoie des erreurs 500 ; les journaux indiquent `No space left on device`.
- **14:04** – `df -h` montre 40 % d'utilisation seulement : l'équipe soupçonne d'abord un bug de l'application.
- **14:10** – `df -i` révèle que **100 %** des inodes de la partition sont utilisés.
- **14:13** – `find` localise plus de 4 millions de fichiers dans le répertoire des sessions.
- **14:20** – suppression des sessions de plus de 24 heures ; l'application repart.

## Impact

Application indisponible pendant 18 minutes en début d'après-midi. Les utilisateurs connectés ont dû se reconnecter.

## Cause racine

Une mise à jour de l'image du serveur avait désactivé la tâche planifiée de nettoyage des sessions. Les fichiers de session, de quelques octets chacun, se sont accumulés pendant des semaines. Ils n'occupaient presque pas d'espace disque, mais chacun consommait un **inode**, et le système de fichiers en avait un nombre fixe.

```bash
df -i /var
Filesystem      Inodes   IUsed IFree IUse% Mounted on
/dev/sdb1      4194304 4194304     0  100% /var
```

## Ce qui nous a sauvés

Le réflexe de lancer `df -i` après un `df -h` rassurant, appris lors d'une panne précédente. Sans lui, l'équipe serait sans doute partie sur la piste d'un bug applicatif, puisque les journaux de l'application étaient les seuls à signaler l'erreur. La suppression a été faite avec `find -mmin +1440 -delete` plutôt qu'avec `rm *`, qui aurait échoué avec « Argument list too long » sur des millions de fichiers.

## Actions correctives

1. Supervision du taux d'utilisation des inodes, en plus de l'espace disque.
2. Nettoyage des sessions intégré à l'application plutôt que confié à une tâche système.
3. Test de non-régression des tâches planifiées après chaque mise à jour de l'image.

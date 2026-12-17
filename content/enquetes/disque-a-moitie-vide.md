---
title: "Plus de place sur un disque à moitié vide"
type: enquete
author: ArthurMages
date: 2026-12-17
cause: stockage
difficulte: 2
tags: [linux, inodes, php, systemd]
source: 2026-11-27-inodes-epuises
summary: "Une application PHP renvoie des erreurs 500 : « No space left on device ». Pourtant, df affiche 40 % d'utilisation. Où est passée la place ?"
---

## Le dossier

En début d'après-midi, une application PHP se met à renvoyer des erreurs 500. Ses journaux répètent `No space left on device` à chaque connexion d'un utilisateur. L'équipe vérifie aussitôt l'espace disque : la partition `/var` n'est remplie qu'à 40 %. Personne n'a déployé ni modifié la configuration depuis plusieurs jours. La seule opération récente est une mise à jour de l'image du serveur, trois semaines plus tôt.

## Indice 1 – L'espace disque

```text
$ df -h /var
Filesystem      Size  Used Avail Use% Mounted on
/dev/sdb1        64G   26G   38G  40% /var
$ touch /var/tmp/test
touch: cannot touch '/var/tmp/test': No space left on device
```

## Indice 2 – Une autre façon de compter

```text
$ df -i /var
Filesystem      Inodes   IUsed IFree IUse% Mounted on
/dev/sdb1      4194304 4194304     0  100% /var
```

## Indice 3 – Le répertoire des sessions

```text
$ find /var/lib/php/sessions -type f | wc -l
4187233
$ du -sh /var/lib/php/sessions
1.2G    /var/lib/php/sessions
$ ls -lt /var/lib/php/sessions | tail -n 1
-rw------- 1 www-data www-data 87 sess_4f1c9e2a7b
```

## Indice 4 – Les tâches planifiées

```text
$ systemctl list-timers --all | grep -i php
$ systemctl status phpsessionclean.timer
○ phpsessionclean.timer - Clean PHP session files every 30 mins
     Loaded: loaded (/lib/systemd/system/phpsessionclean.timer; disabled)
     Active: inactive (dead)
```

## Solution

Le disque n'est pas plein en **octets** mais en **inodes** (indice 2). Chaque fichier consomme un inode, quelle que soit sa taille, et un système de fichiers ext4 en dispose d'un nombre fixé à sa création. Plus de quatre millions de fichiers de session, de quelques dizaines d'octets chacun, occupent à peine plus d'un gigaoctet mais tous les inodes de la partition (indice 3).

Ces sessions auraient dû être supprimées toutes les 30 minutes par le minuteur `phpsessionclean.timer`. La mise à jour de l'image l'a laissé désactivé (indice 4) : les sessions expirées se sont accumulées pendant trois semaines, jusqu'à épuiser les inodes.

Pour rétablir le service, on supprime les sessions de plus de 24 heures avec `find /var/lib/php/sessions -type f -mmin +1440 -delete`. Un `rm *` échouerait avec « Argument list too long » sur des millions de fichiers. Ensuite, on réactive le minuteur et on supervise le taux d'inodes utilisés en plus de l'espace disque. La leçon : quand `df -h` rassure, lancer aussi `df -i`.

---
title: "Le serveur qui ne trouvait plus personne"
type: enquete
author: ArthurMages
date: 2026-12-01
cause: dns
difficulte: 2
tags: [dns, linux, systemd-resolved]
source: 2026-11-29-resolv-conf-ecrase
summary: "Après un redémarrage, un serveur résout les noms publics mais plus aucun nom interne. Le réseau répond, le serveur DNS aussi. Que s'est-il passé ?"
---

## Le dossier

Un redémarrage planifié a eu lieu à 6 h pour appliquer des mises à jour du noyau. Depuis, les sauvegardes échouent avec `Temporary failure in name resolution` quand elles contactent les serveurs internes. Les noms publics, eux, se résolvent normalement, et le serveur DNS interne répond aux autres machines du réseau.

## Indice 1 – La résolution d'un nom interne

```text
$ getent hosts sauvegarde.interne.example.org
$ echo $?
2
$ dig +short sauvegarde.interne.example.org @192.0.2.53
192.0.2.80
```

## Indice 2 – Le fichier de configuration du résolveur

```text
$ cat /etc/resolv.conf
nameserver 127.0.0.53
options edns0 trust-ad
search .
```

## Indice 3 – La nature de ce fichier

```text
$ ls -l /etc/resolv.conf
lrwxrwxrwx 1 root root 39 /etc/resolv.conf -> ../run/systemd/resolve/stub-resolv.conf
$ resolvectl dns
Global:
Link 2 (eth0): 198.51.100.1
```

## Solution

Le serveur DNS interne `192.0.2.53` répond bien (indice 1), mais la machine ne l'interroge plus. Avant le redémarrage, il avait été ajouté **à la main** dans `/etc/resolv.conf`. Or ce fichier est un lien vers un fichier **généré** par `systemd-resolved` (indice 3). Au redémarrage, il a été régénéré à partir de la vraie configuration réseau, qui ne connaît que le résolveur public `198.51.100.1` (indice 3). La modification manuelle a donc disparu.

La correction consiste à déclarer le serveur DNS interne dans la configuration réseau (Netplan, NetworkManager) plutôt que dans le fichier généré. La leçon : ne jamais modifier à la main un fichier généré par un service.

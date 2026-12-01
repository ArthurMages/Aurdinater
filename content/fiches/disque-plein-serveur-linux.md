---
title: "Disque plein sur un serveur Linux : que faire ?"
type: fiche
author: ArthurMages
date: 2026-11-30
category: linux
tags: [linux, incident, stockage]
summary: "Les commandes à lancer dans l'ordre pour retrouver de l'espace sans casser la production."
---

## Symptôme

Erreurs `No space left on device`, application arrêtée, alerte de remplissage du système de fichiers.

## Diagnostic

```bash
# 1. Quel système de fichiers est plein ? (espace ET inodes)
df -h
df -i

# 2. Quels répertoires occupent le plus de place ?
sudo du -xh / --max-depth=2 2>/dev/null | sort -rh | head -20

# 3. Fichiers supprimés mais encore ouverts par un processus
sudo lsof +L1
```

## Résolution

1. **Journaux** : `sudo journalctl --vacuum-size=500M` et vérifier la rotation dans `/etc/logrotate.d/`.
2. **Fichier supprimé encore ouvert** : redémarrer proprement le service qui le tient (`systemctl restart <service>`).
3. **Cache de paquets** : `sudo apt clean` ou `sudo dnf clean all`.
4. **Images Docker inutilisées** : `docker system prune` après vérification.

Ne jamais supprimer à l'aveugle des fichiers dans `/var/lib`.

## Prévention

Mettre en place une alerte prédictive de remplissage (voir l'article sur Prometheus) et une rotation des journaux adaptée.

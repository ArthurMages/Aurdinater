---
title: "Pod en CrashLoopBackOff : que faire ?"
type: fiche
author: Simon-grd
date: 2026-11-26
category: kubernetes
tags: [kubernetes, incident, pods]
summary: "La démarche de diagnostic, dans l'ordre, quand un pod redémarre en boucle."
---

## Symptôme

`kubectl get pods` affiche un pod au statut `CrashLoopBackOff` avec un compteur `RESTARTS` qui augmente.

## Diagnostic

```bash
# 1. Événements et raison du dernier arrêt (OOMKilled, Error, code de sortie)
kubectl describe pod <pod> -n <namespace>

# 2. Journaux du conteneur précédent, celui qui a planté
kubectl logs <pod> -n <namespace> --previous

# 3. Consommation de ressources si le pod tient quelques secondes
kubectl top pod <pod> -n <namespace>
```

## Résolution

1. **OOMKilled** : augmenter `resources.limits.memory` ou corriger la fuite mémoire.
2. **Code de sortie 1** : erreur applicative, lire les journaux `--previous` (variable d'environnement ou secret manquant le plus souvent).
3. **Sonde de vivacité trop stricte** : augmenter `initialDelaySeconds` de la `livenessProbe`.
4. **Image ou commande erronée** : vérifier `command` et `args` dans le manifeste.

## Prévention

Superviser le nombre de redémarrages avec l'alerte `KubePodCrashLooping` et tester les manifestes en préproduction.

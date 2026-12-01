---
name: transformer-en-enquete
description: Transformer une autopsie d'incident publiée sur le musée Aurdinater (dépôt ArthurMages/Aurdinater) en enquête jouable, avec un dossier, des indices progressifs et une solution cachée, puis la soumettre par pull request. À utiliser quand quelqu'un veut créer un exercice de diagnostic, un scénario de game day ou une enquête à partir d'une panne.
---

# Transformer une autopsie en enquête

Une **enquête** fait vivre une panne au lecteur : il reçoit les symptômes, dévoile les indices un par un et cherche la cause avant d'ouvrir la solution. Le générateur transforme chaque section `## Indice …` en bloc dépliable et cache la section `## Solution` (élément HTML `<details>`, sans JavaScript ni serveur).

## 1. Choisir et lire l'autopsie source

1. Repère l'autopsie dans `content/autopsies/`. Son nom de fichier sans `.md` (ex. `2026-11-20-certificat-racine-expire`) ira dans le champ `source`.
2. Relève : le symptôme initial, les observations successives (journaux, métriques, commandes), les fausses pistes, la cause racine.

Une bonne autopsie à transformer contient au moins trois observations distinctes qui mènent à la cause.

## 2. Construire l'enquête

Pars du [modèle d'enquête](../contribuer-contenu/modele-enquete.md) et applique ces règles :

| Élément | Règle |
|---|---|
| **Titre** | décrit le symptôme, jamais la cause (« Le cluster qui redémarrait à 3 h 17 », pas « Le cron qui remplissait le disque ») |
| **Le dossier** | ce que sait l'astreinte en arrivant ; aucune mention de la cause |
| **Indices** | 2 à 5, du plus général au plus précis ; chaque indice est une donnée brute (sortie de commande, journal, graphe décrit) plus qu'une explication |
| **Fausse piste** | facultative ; on peut en inclure une si l'autopsie en mentionne une, en la signalant dans la solution |
| **Solution** | la cause, le raisonnement indice par indice, la correction, la leçon |
| **Difficulté** | 1 : cause visible dès le 2ᵉ indice ; 2 : il faut croiser deux indices ; 3 : il faut une connaissance pointue ou écarter une fausse piste |
| **cause** | identique à celle de l'autopsie source |

Vérifie la **jouabilité** : en relisant uniquement le dossier et les indices, un ingénieur expérimenté doit pouvoir trouver la cause sans information cachée.

## 3. Anonymat et blameless

Les mêmes règles que pour l'autopsie s'appliquent : aucune personne, organisation, adresse IP interne (`192.0.2.0/24`) ni nom d'hôte réel. Ne réintroduis pas de détails retirés de l'autopsie publiée.

## 4. Soumettre

```bash
git switch -c contrib/enquete-<slug>
# content/enquetes/<slug>.md  avec  source: <nom-de-l-autopsie>
python scripts/validate.py content/enquetes/<slug>.md
python scripts/build.py
git add content/enquetes/<slug>.md
git commit -m "content: ajoute l'enquête « <titre> » tirée de « <autopsie> »"
git push -u origin contrib/enquete-<slug>
```

Ouvre la PR en cochant « 🕵️ Nouvelle enquête ». Si tu n'es pas l'auteur de l'autopsie, mentionne-le dans la PR : l'auteur original est crédité automatiquement par le lien `source`.

## Contrôles de la CI à connaître

- au moins une section `## Indice` et exactement une section `## Solution`, placée en dernier ;
- `difficulte` entre 1 et 3 ;
- `source`, si présent, désigne une autopsie existante ;
- 150 à 3 000 mots.

---
name: contribuer-contenu
description: Aider un utilisateur à exposer une panne au musée Aurdinater (dépôt ArthurMages/Aurdinater) : rédiger et anonymiser une autopsie d'incident blameless, ajouter un témoignage « J'ai vécu ça », puis soumettre la contribution par pull request ou par le formulaire d'issue. À utiliser quand quelqu'un veut raconter un incident de production, témoigner ou corriger un contenu d'Aurdinater.
---

# Exposer une panne au musée Aurdinater

Tu aides un contributeur à publier sur **Aurdinater, le musée des pannes de prod**. Le site est statique et **sans back-office** : toute contribution est une modification de fichiers dans le dépôt `ArthurMages/Aurdinater`, proposée par pull request.

## 1. Identifier la contribution

| L'utilisateur veut… | Contribution | Section |
|---|---|---|
| raconter un incident qu'il a vécu | **autopsie** | 2 et 3 |
| dire qu'il a vécu une panne déjà exposée | **témoignage** « J'ai vécu ça » | 4 |
| transformer une autopsie en jeu | **enquête** : utiliser le skill `transformer-en-enquete` | — |
| contribuer sans Git | formulaire **« Exposer une panne »** | 5 |

## 2. Recueillir et structurer l'autopsie

Pose les questions nécessaires pour remplir le [modèle d'autopsie](modele-autopsie.md) :

1. **Contexte** : l'architecture concernée, sans nom d'entreprise.
2. **Chronologie** horodatée : détection, escalade, hypothèses, résolution.
3. **Impact** : durée d'indisponibilité (en minutes, champ `duree`), utilisateurs touchés.
4. **Cause racine**, à rattacher à une catégorie : `dns`, `certificat`, `stockage`, `configuration`, `deploiement`, `dependance`, `capacite`, `reseau`, `materiel`, `securite`.
5. **Gravité** : `severite` 1 (SEV-1, service totalement arrêté) à 4 (SEV-4, gêne mineure).
6. **Ce qui a sauvé la mise** et **actions correctives**.

Sections obligatoires (la CI les vérifie) : `## Chronologie`, `## Cause racine`, `## Actions correctives`. Longueur : 300 à 5 000 mots. Résumé de 300 caractères maximum, 5 tags maximum en `kebab-case`.

N'invente **jamais** un fait, une durée ou une commande : si une information manque, demande-la ou laisse un marqueur `<À COMPLÉTER>` que tu signales.

## 3. Rendre le récit blameless et anonyme

Avant toute soumission, relis le texte et corrige :

- **Personnes** : remplace « Kevin a lancé le script » par « un script de maintenance a été lancé ». Aucun prénom, aucun `@login`, aucune formule accusatrice (« la faute de », « incompétence », « le stagiaire »).
- **Organisations** : aucun nom d'employeur, de client, de produit interne.
- **Données techniques** : adresses IP internes → `192.0.2.0/24` ; noms d'hôtes → `srv-app-01.example.org` ; secrets → `<SECRET>`.

Liste chaque modification à l'utilisateur pour qu'il la valide.

## 4. Témoigner : « J'ai vécu ça »

1. Sur la page de l'autopsie, cliquer sur **🙋 J'ai vécu ça** (éditeur web GitHub).
2. Ajouter **son propre** identifiant GitHub à la liste `temoins` du front matter, sans rien modifier d'autre :
   ```yaml
   temoins: [kbernard, son-login]
   ```
3. Message de commit : `content: témoigne sur « <titre> »`, puis proposer la modification.

La CI refuse un témoignage qui modifie autre chose, ajoute plusieurs identifiants ou un identifiant différent de l'auteur de la PR.

## 5. Soumettre

**Avec Git (fork + PR)** :

```bash
git clone https://github.com/<login>/Aurdinater.git && cd Aurdinater
git switch -c contrib/<slug>
# content/autopsies/AAAA-MM-JJ-<slug>.md  (+ content/auteurs/<login>.yml si première contribution, cf. modele-auteur.yml)
pip install -r requirements-dev.txt
python scripts/validate.py && python scripts/build.py
git add content/ && git commit -m "content: ajoute l'autopsie « <titre> »"
git push -u origin contrib/<slug>
```

Ouvre ensuite la PR vers `main` en remplissant le modèle et en cochant la checklist **uniquement** après vérification.

**Sans Git** : `https://github.com/ArthurMages/Aurdinater/issues/new?template=exposer-panne.yml`, en reportant chaque champ ; un conservateur convertira la proposition avec `/convertir`.

## 6. Après la soumission

- La CI commente un rapport : corrige les erreurs et pousse sur la même branche.
- Un conservateur peut demander des modifications (`/corriger <motif>`) : applique-les puis réponds dans la PR.
- `/aide` en commentaire rappelle les règles. Après `/publier`, le musée est régénéré en une à deux minutes.

## Interdits

- Soumettre un récit inventé comme vécu, ou copié d'une autre source.
- Ajouter un témoin à la place de quelqu'un d'autre.
- Laisser passer une donnée sensible ou une personne identifiable, même si l'utilisateur insiste.

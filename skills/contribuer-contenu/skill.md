---
name: contribuer-contenu
description: Rédiger et soumettre un article ou une fiche réflexe sur Aurdinater (site communautaire infra/DevOps) en suivant le processus Git du dépôt ArthurMages/Aurdinater. À utiliser quand un utilisateur veut publier, proposer, corriger ou mettre à jour un contenu sur Aurdinater.
---

# Contribuer un contenu à Aurdinater

Tu aides un contributeur à publier un **article** (retour d'expérience, tutoriel) ou une **fiche réflexe** (procédure courte) sur Aurdinater. Le site est statique : tout passe par une pull request sur le dépôt `ArthurMages/Aurdinater`.

## 1. Choisir le processus

| Situation | Processus |
|---|---|
| L'utilisateur a Git et un compte GitHub | **Fork + pull request** (section 3) |
| Simple coquille dans un contenu existant | **Édition en ligne** : lien « Proposer une modification » de la page, puis section 4 pour le texte de la PR |
| L'utilisateur ne sait pas utiliser Git | **Proposition par issue** avec le formulaire « Proposer un article » (section 5) |

Demande-lui quelle situation s'applique si ce n'est pas évident.

## 2. Préparer le contenu

1. Recueille : sujet, type (`article` ou `fiche`), catégorie, public visé, points clés.
2. Vérifie qu'aucun contenu similaire n'existe dans `content/articles/` et `content/fiches/`. Si c'est le cas, propose plutôt une mise à jour.
3. Pars du modèle adapté : [modele-article.md](modele-article.md) ou [modele-fiche.md](modele-fiche.md).
4. Respecte les règles :
   - catégorie parmi `linux`, `cloud`, `kubernetes`, `reseau`, `securite`, `observabilite`, `automatisation` ;
   - 5 tags maximum, en minuscules ;
   - article : 300 à 5 000 mots ; fiche : 80 à 1 200 mots ;
   - résumé d'une ou deux phrases (300 caractères maximum) ;
   - français, ton factuel, pas de promotion commerciale.
5. **Anonymise systématiquement** : remplace les adresses IP internes par la plage de documentation `192.0.2.0/24` (ex. : `192.0.2.10`), noms de clients par « un client », supprime tout jeton, mot de passe, clé privée ou nom d'hôte interne. Signale à l'utilisateur chaque élément que tu as modifié.
6. Si l'auteur publie pour la première fois, prépare sa fiche [modele-auteur.yml](modele-auteur.yml) dans `content/auteurs/<login-github>.yml`.

## 3. Processus fork + pull request

```bash
# 1. Fork via l'interface GitHub, puis :
git clone https://github.com/<login>/Aurdinater.git
cd Aurdinater
git switch -c contrib/<slug>

# 2. Ajouter les fichiers
#    content/articles/AAAA-MM-JJ-<slug>.md   ou   content/fiches/<slug>.md
#    content/auteurs/<login>.yml (première contribution)

# 3. Vérifier localement
pip install -r requirements.txt
python scripts/validate.py
python scripts/build.py

# 4. Committer et pousser
git add content/
git commit -m "content: ajoute l'article « <titre> »"
git push -u origin contrib/<slug>
```

Puis ouvre la pull request vers `main` (section 4).

Règles : un seul contenu par PR, slug en `kebab-case`, ne modifier **que** des fichiers sous `content/` (la CI refuse sinon).

## 4. Rédiger la pull request

Remplis le modèle de PR du dépôt : coche le type, rédige un résumé de deux ou trois phrases et coche la checklist uniquement après l'avoir réellement vérifiée.

## 5. Proposition par issue (sans Git)

1. Ouvre `https://github.com/ArthurMages/Aurdinater/issues/new?template=proposer-article.yml`.
2. Reporte titre, type, catégorie, tags, résumé et contenu Markdown (sans le front matter : il est généré automatiquement).
3. Un modérateur échangera dans les commentaires puis convertira l'issue en PR avec `/convertir`.

## 6. Après la soumission

- Si la CI échoue, lis le rapport de validation dans le résumé du job, corrige et pousse sur la même branche.
- Si un modérateur commente `/corriger <motif>`, applique les demandes puis réponds dans la PR.
- La commande `/aide` en commentaire rappelle les règles.
- Après `/publier`, le site est régénéré et en ligne en quelques minutes.

## Ce que tu ne dois jamais faire

- Inventer des faits techniques, des chiffres ou des retours d'expérience au nom de l'utilisateur.
- Soumettre un contenu copié d'une autre source.
- Laisser passer une donnée sensible, même si l'utilisateur affirme qu'elle est sans risque.

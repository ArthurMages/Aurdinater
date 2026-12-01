# Aurdinater

> **Le musée des pannes de prod.** Autopsies d'incidents racontées par celles et ceux qui les ont vécus, enquêtes à résoudre indice par indice, et le baromètre officiel du « c'est encore le DNS ».

[![Génération et publication du site](https://github.com/ArthurMages/Aurdinater/actions/workflows/deploy.yml/badge.svg)](https://github.com/ArthurMages/Aurdinater/actions/workflows/deploy.yml)

🌐 **Site en ligne : <https://arthurmages.github.io/Aurdinater/>**

## Concept

Chaque équipe d'exploitation a son histoire de panne mémorable : le certificat expiré un 31 décembre, le `rm -rf` dans le mauvais terminal, la migration DNS qui devait durer cinq minutes. Ces histoires sont précieuses, car on apprend bien plus d'une panne que d'un tutoriel. Pourtant, elles restent enfouies dans des post-mortems internes que personne ne relit.

**Aurdinater** est un site **statique** et **communautaire** francophone destiné aux SRE, ingénieurs DevOps, administrateurs systèmes et développeurs qui font tourner de la production. Il en fait un **musée public des pannes**, alimenté exclusivement par contributions Git.

### Les trois salles du musée

| Salle | Ce que l'on y trouve | Contribution |
|---|---|---|
| 🩻 **Autopsies** | Récits d'incidents réels, anonymisés et *blameless* : chronologie, impact, cause racine, ce qui a sauvé la mise, actions correctives. Chaque autopsie porte une **gravité** (SEV-1 à SEV-4), une **durée d'indisponibilité** et une **cause racine**. | Un fichier Markdown par autopsie |
| 🕵️ **Enquêtes** | Des pannes transformées en **jeu d'enquête** : le lecteur reçoit les symptômes, dévoile les indices un par un (logs, métriques, commandes) et tente de trouver la cause avant d'ouvrir la solution. Idéal pour former les juniors ou animer une session d'astreinte. | Un fichier Markdown avec des sections `Indice` et `Solution` |
| 📊 **Baromètre des causes** | Le classement, recalculé à chaque publication, des causes racines les plus fréquentes (DNS, certificat, configuration, déploiement…), avec le cumul des heures d'indisponibilité. | Calculé automatiquement par la CI |

Et une micro-contribution propre au site : **« J'ai vécu ça »**. Chaque autopsie affiche la liste de ses **témoins**, ces lecteurs qui ont subi la même panne chez eux. Pour s'y ajouter, il suffit d'une pull request d'une ligne qui ajoute son identifiant GitHub dans le champ `temoins` de l'autopsie. C'est la porte d'entrée idéale pour une toute première contribution open source.

### Principes

- **100 % statique** : aucune base de données ni back-end. Le site, les indices interactifs (`<details>` HTML natif) et le baromètre sont générés à partir des fichiers Markdown du dépôt.
- **Contributions asynchrones par Git** : toute contribution est une *pull request* ; le site est régénéré et publié par intégration continue à chaque fusion.
- **Blameless et anonyme** : on raconte des systèmes qui tombent, pas des personnes qui échouent. Ni noms de collègues ou de clients, ni secrets, ni adresses internes : la CI y veille.
- **Relecture par les pairs** : validation automatique, puis humaine, avant toute publication.
- **Ouvert** : contenus sous licence CC BY-SA 4.0, code sous licence MIT.

### Public visé

- **Praticiens** qui veulent partager une panne marquante et ce qu'elle leur a appris ;
- **Juniors et étudiants** qui veulent s'entraîner au diagnostic sans casser la production ;
- **Équipes** qui cherchent des scénarios d'entraînement pour leurs astreintes (*game days*).

## Maquette

La maquette haute fidélité est dans le dossier [`maquette/`](maquette/) : deux pages HTML statiques, ouvrables directement dans un navigateur.

### Accueil du musée — [`maquette/index.html`](maquette/index.html)

![Maquette de la page d'accueil d'Aurdinater](maquette/accueil.png)

- **Compteurs** (autopsies, heures d'indisponibilité, enquêtes, témoins) ;
- **Panne de la semaine** mise en vitrine, avec sa frise chronologique ;
- **Baromètre des causes** et son verdict ;
- **Enquêtes ouvertes** classées par difficulté ;
- **Appel à contribution** rappelant le parcours Git.

### Page d'enquête — [`maquette/enquete.html`](maquette/enquete.html)

![Maquette d'une page d'enquête](maquette/enquete.png)

Le lecteur lit le dossier, déplie les indices un à un, formule son hypothèse puis révèle la solution. L'interactivité repose uniquement sur l'élément HTML natif `<details>` : ni JavaScript obligatoire, ni serveur.

> **Pas de back-office.** Chaque donnée affichée est calculée au moment de la génération à partir des fichiers du dépôt (front matter des autopsies, liste des témoins). Le site ne collecte rien sur ses lecteurs : pas de compteur de vues, pas de score de résolution.

## Processus de contribution

Toutes les contributions passent par **Git** : il n'existe aucun back-office. Le dépôt est la seule source de vérité et le site est entièrement régénéré par l'intégration continue à chaque fusion sur `main`.

### Organisation des contenus

```text
content/
├── articles/              # Retours d'expérience et tutoriels
│   └── 2026-11-28-migrer-vmware-proxmox.md
├── fiches/                # Fiches réflexes (runbooks courts)
│   └── disque-plein-noeud-kubernetes.md
└── auteurs/               # Un fichier YAML par contributeur
    └── jdupont.yml
```

Chaque contenu est un fichier **Markdown** précédé d'un en-tête **YAML** (*front matter*) :

```markdown
---
title: "Migrer 200 VM de VMware vers Proxmox sans interruption"
type: article                 # article | fiche
author: jdupont               # identifiant = nom du fichier dans content/auteurs/
date: 2026-11-28
category: linux               # linux | cloud | kubernetes | reseau | securite | observabilite | automatisation
tags: [proxmox, virtualisation, migration]
summary: "Inventaire, conversion des disques, bascule réseau progressive."
---

## Contexte
...
```

Et chaque auteur est décrit une seule fois :

```yaml
# content/auteurs/jdupont.yml
name: Jeanne D.
github: jdupont
bio: "Ingénieure systèmes, 10 ans de prod Linux."
```

### Processus 1 – Fork et pull request (processus principal)

Inspiré de [Brown Bag Lunch](https://github.com/bbl/bbl.github.io), c'est le processus de référence pour toute nouvelle publication.

```mermaid
flowchart LR
    A[Fork du dépôt] --> B[Branche contrib/slug]
    B --> C[Ajout article + fiche auteur]
    C --> D[Pull request]
    D --> E{CI : validation automatique}
    E -- échec --> C
    E -- succès --> F[Relecture par un modérateur]
    F -- modifications demandées --> C
    F -- approuvé --> G[Fusion sur main]
    G --> H[Génération + publication GitHub Pages]
```

1. **Forker** le dépôt `ArthurMages/Aurdinater` sur son compte GitHub.
2. Créer une branche nommée `contrib/<slug-du-contenu>` :
   ```bash
   git clone https://github.com/<votre-compte>/Aurdinater.git
   cd Aurdinater
   git switch -c contrib/migrer-vmware-proxmox
   ```
3. Ajouter le fichier Markdown dans `content/articles/` (ou `content/fiches/`) en respectant le front matter, et, pour une première contribution, sa fiche `content/auteurs/<login>.yml`.
4. Vérifier localement (optionnel mais recommandé) : `python scripts/validate.py` puis `python scripts/build.py`.
5. Committer avec un message explicite (`content: ajoute l'article « Migrer 200 VM… »`) et pousser.
6. Ouvrir une **pull request** vers `main` en remplissant le modèle proposé.
7. La **CI** valide automatiquement la contribution et poste un rapport ; un **modérateur** relit puis fusionne.
8. À la fusion, le site est **régénéré et publié** automatiquement.

### Processus 2 – Édition en ligne (corrections rapides)

Pour corriger une coquille ou mettre à jour une commande obsolète, chaque page du site affiche un lien **« Proposer une modification »**. Il ouvre l'éditeur web de GitHub sur le fichier source : GitHub crée automatiquement le fork, la branche et la pull request. Aucun outil local n'est nécessaire. La PR suit ensuite le même circuit de validation que le processus 1.

### Processus 3 – Proposition par issue (sans Git)

Pour les contributeurs qui ne maîtrisent pas Git, un **formulaire d'issue** « Proposer un article » demande le titre, le type, la catégorie, les tags, le résumé et le contenu en Markdown.

1. Le contributeur remplit le formulaire ; l'issue reçoit le label `article`.
2. Un modérateur échange avec lui dans les commentaires pour affiner le contenu.
3. Quand la proposition est prête, le modérateur tape la commande `/convertir` : un workflow transforme l'issue en fichier Markdown et ouvre automatiquement la pull request correspondante, en créditant l'auteur de l'issue.
4. La PR suit le circuit habituel (validation CI, relecture, fusion).

### Commandes GitOps

La relecture est pilotée **depuis les commentaires** des pull requests et des issues, à la manière des bots Prow/Kubernetes. Un workflow GitHub Actions écoute les commentaires, vérifie que leur auteur est bien **modérateur** (liste dans `.github/MODERATEURS`) et exécute l'action :

| Commande | Où | Effet |
|---|---|---|
| `/relire` | PR | S'assigne la relecture, ajoute le label `en-relecture` |
| `/approuver` | PR | Approuve la contribution, ajoute le label `approuve` |
| `/corriger <motif>` | PR | Demande des modifications, ajoute le label `a-corriger` et poste le motif |
| `/publier` | PR | Fusionne la PR (*squash*) si la CI est verte et la PR approuvée → publication |
| `/refuser <motif>` | PR / issue | Ferme avec un message de refus motivé (modèle de réponse) |
| `/convertir` | Issue | Transforme une proposition d'issue en pull request (processus 3) |

Les contributeurs disposent aussi de la commande `/aide`, qui répond avec le rappel des règles de contribution.

### Règles de contribution

- Contenus **originaux**, rédigés en **français**, sans données sensibles (adresses IP internes, noms de clients, secrets…).
- Un contenu = une pull request.
- Images dans `content/images/`, 500 Ko maximum chacune.
- Les contenus sont publiés sous licence **CC BY-SA 4.0** ; en ouvrant une PR, l'auteur accepte cette licence.
- Le détail figure dans [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Génération du site

Le site est produit par un **générateur Python maison** (`scripts/build.py`) basé sur [Python-Markdown](https://python-markdown.github.io/) et [Jinja2](https://jinja.palletsprojects.com/). Ce choix plutôt qu'un générateur existant (Hugo, Jekyll) permet de lire exactement la structure de contenus décrite plus haut et de partager le code de lecture avec le script de validation des contributions.

```text
content/*.md ──► scripts/contenus.py ──► scripts/build.py ──► public/
 (Markdown +       (lecture du front       (Markdown → HTML,     (site statique
  front matter)     matter, auteurs)        gabarits Jinja2)      prêt à publier)
```

| Élément | Rôle |
|---|---|
| `site.yml` | Titre, URL, dépôt et liste des catégories autorisées |
| `scripts/contenus.py` | Lecture des contenus et des auteurs (partagé avec la validation) |
| `scripts/build.py` | Génération des pages d'accueil, de contenu, de catégorie et d'auteur |
| `templates/` | Gabarits HTML Jinja2 (repris de la maquette) |
| `static/` | Feuille de style |
| `tests/` | Tests unitaires `pytest` |

### Générer et tester en local

Prérequis : Python 3.10 ou plus.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt

python -m pytest                   # tests unitaires
python scripts/build.py            # génère le site dans public/
python -m http.server -d public    # aperçu sur http://localhost:8000
```

Les liens du site sont relatifs : il fonctionne aussi bien en local qu'à la racine d'un domaine ou dans le sous-dossier `/Aurdinater/` de GitHub Pages.

## Publication continue

```mermaid
flowchart LR
    A[Push / fusion sur main] --> B[Workflow deploy.yml]
    B --> C[Tests pytest]
    C --> D[scripts/build.py → public/]
    D --> E[Branche gh-pages]
    E --> F[GitHub Pages]
```

Le workflow [`deploy.yml`](.github/workflows/deploy.yml) s'exécute à chaque modification de `main` (et manuellement) :

1. **Prépare l'environnement** : Python 3.12 et dépendances figées (`requirements-dev.txt`), avec cache pip ;
2. **Teste** le générateur (`pytest`) : un générateur cassé ne publie rien ;
3. **Génère** le site dans le répertoire `public/` ;
4. **Publie** ce répertoire sur la branche dédiée **`gh-pages`** (historique écrasé à chaque publication pour garder le dépôt léger).

**GitHub Pages** est configuré (*Settings → Pages*) pour servir la racine de la branche `gh-pages`. Le site est en ligne à l'adresse <https://arthurmages.github.io/Aurdinater/> environ une minute après chaque fusion.

## Modération des contributions

En cas d'afflux de contributions, la relecture humaine devient le goulot d'étranglement. L'objectif est que le modérateur ne reçoive **que des contributions déjà conformes**, triées et annotées. Les options ci-dessous sont classées par **priorité décroissante** (rapport valeur / effort).

| # | Option | Valeur | Faisabilité |
|---|---|---|---|
| 1 | Validation du format et des métadonnées | ★★★ | Élevée |
| 2 | Détection de secrets et de données sensibles | ★★★ | Élevée |
| 3 | Contrôle du périmètre de la pull request | ★★★ | Élevée |
| 4 | Test de génération du site | ★★★ | Élevée |
| 5 | Protection de branche et relecture obligatoire | ★★★ | Élevée |
| 6 | Filtrage du contenu indésirable (mots interdits, liens promotionnels) | ★★☆ | Élevée |
| 7 | Étiquetage automatique | ★★☆ | Élevée |
| 8 | Rapport de validation et score de qualité | ★★☆ | Moyenne |
| 9 | Détection de doublons | ★★☆ | Moyenne |
| 10 | Commandes GitOps de modération | ★★☆ | Moyenne |
| 11 | Vérification des liens morts | ★★☆ | Moyenne |
| 12 | Anti-spam et limitation par contributeur | ★☆☆ | Moyenne |
| 13 | Correction orthographique et grammaticale | ★☆☆ | Moyenne |
| 14 | Vote communautaire | ★☆☆ | Moyenne |
| 15 | Analyse et scoring par IA | ★★☆ | Faible |
| 16 | Détection de plagiat | ★☆☆ | Faible |

### 1. Validation du format et des métadonnées

- **Description** : vérifier que chaque fichier ajouté respecte les conventions : emplacement, nom en `kebab-case`, front matter YAML valide, champs obligatoires présents, catégorie autorisée, date valide, tags limités à 5, auteur existant dans `content/auteurs/`, longueur minimale et maximale.
- **Valeur** : élimine la majorité des allers-retours de relecture (« il manque le résumé », « mauvaise catégorie »). Le contributeur est corrigé en quelques secondes par la CI au lieu d'attendre un humain.
- **Faisabilité** : élevée. Script Python (`PyYAML`) exécuté par un workflow GitHub Actions sur `pull_request`, ou validation par schéma JSON (`check-jsonschema`). Le statut du job bloque la fusion.

### 2. Détection de secrets et de données sensibles

- **Description** : rechercher dans les contenus des jetons d'API, clés privées, mots de passe, adresses IP privées (RFC 1918), adresses e-mail personnelles ou noms d'hôtes internes, très fréquents dans des retours d'expérience infra.
- **Valeur** : protège les contributeurs et leurs employeurs d'une fuite publique et irréversible (l'historique Git est public). Gain de temps : le modérateur n'a pas à relire chaque bloc de code ligne par ligne.
- **Faisabilité** : élevée. Expressions régulières (motifs AWS, GitHub, Slack, `BEGIN PRIVATE KEY`, IP privées) dans le script de validation ; en complément, l'action `gitleaks/gitleaks-action` et le *secret scanning* natif de GitHub (gratuit pour les dépôts publics).

### 3. Contrôle du périmètre de la pull request

- **Description** : vérifier qu'une PR de contenu ne modifie **que** des fichiers de `content/` (pas les workflows, scripts ou gabarits), qu'elle ne contient qu'un seul contenu et que les images respectent le format et la taille maximale.
- **Valeur** : sécurité (un contributeur malveillant ne peut pas modifier la CI pour exfiltrer des secrets) et relecture plus simple.
- **Faisabilité** : élevée. Liste des fichiers modifiés via `git diff --name-only origin/main...HEAD` dans le workflow ; `CODEOWNERS` pour imposer la relecture des mainteneurs sur `.github/` et `scripts/`.

### 4. Test de génération du site

- **Description** : générer entièrement le site sur chaque PR, sans le publier, pour s'assurer que la contribution ne casse pas la génération (Markdown invalide, caractères exotiques, conflit de slug).
- **Valeur** : garantit que `main` est toujours publiable ; aucune fusion ne peut casser le site en production.
- **Faisabilité** : élevée. Le même script de génération que celui du déploiement, exécuté dans le job de validation ; le résultat peut être conservé comme *artifact* pour prévisualisation.

### 5. Protection de branche et relecture obligatoire

- **Description** : interdire la poussée directe sur `main`, exiger une PR, des vérifications CI réussies et au moins une approbation d'un modérateur.
- **Valeur** : garantit que les options 1 à 4 ne peuvent pas être contournées. Socle de toute la modération.
- **Faisabilité** : élevée. Règles de protection de branche (ou *rulesets*) GitHub, configurables par l'interface ou l'API REST, combinées au fichier `CODEOWNERS`.

### 6. Filtrage du contenu indésirable

- **Description** : rejeter ou signaler les contenus contenant des termes injurieux ou discriminants, des liens raccourcis (`bit.ly`…), un nombre anormal de liens externes ou des liens d'affiliation.
- **Valeur** : bloque automatiquement le spam et la publicité déguisée, première cause de pollution des sites ouverts aux contributions.
- **Faisabilité** : élevée. Liste de motifs maintenue dans le dépôt (`scripts/mots_interdits.txt`), comptage des liens dans le Markdown.

### 7. Étiquetage automatique

- **Description** : ajouter automatiquement des labels sur la PR selon le type (`article`, `fiche`), la catégorie, la taille ou le statut de validation.
- **Valeur** : permet aux modérateurs spécialisés (ex. : expert Kubernetes) de filtrer les PR qui les concernent et de prioriser.
- **Faisabilité** : élevée. Action officielle `actions/labeler` (labels selon les chemins) et appel à l'API GitHub depuis le workflow pour les labels de statut.

### 8. Rapport de validation et score de qualité

- **Description** : publier en commentaire de la PR un rapport lisible (erreurs, avertissements) et un **score indicatif** basé sur des critères objectifs : longueur, structure en sections, présence de blocs de code, résumé, tags.
- **Valeur** : le modérateur voit d'un coup d'œil l'état de la contribution et peut traiter en priorité les meilleures ; le contributeur sait quoi corriger.
- **Faisabilité** : moyenne. Le script de validation produit un rapport Markdown (`$GITHUB_STEP_SUMMARY`). Le poster en commentaire depuis une PR issue d'un fork nécessite un workflow `workflow_run` séparé pour des raisons de sécurité des jetons.

### 9. Détection de doublons

- **Description** : comparer le titre et le contenu d'une contribution aux contenus existants pour détecter les doublons ou les quasi-copies.
- **Valeur** : évite au modérateur de devoir connaître tout le catalogue par cœur ; limite les contenus redondants.
- **Faisabilité** : moyenne. Slugs identiques (trivial) ; similarité des titres (`difflib`) et du texte (indice de Jaccard sur des *n-grammes*) en Python, sans dépendance externe.

### 10. Commandes GitOps de modération

- **Description** : piloter le cycle de relecture par des commentaires (`/approuver`, `/corriger`, `/publier`…), réservés aux modérateurs (voir *Commandes GitOps*).
- **Valeur** : actions standardisées, traçables dans l'historique de la PR, utilisables depuis un mobile ; messages de refus homogènes grâce aux modèles de réponse.
- **Faisabilité** : moyenne. Workflow déclenché par `issue_comment`, vérification de l'auteur dans `.github/MODERATEURS`, actions via `actions/github-script`.

### 11. Vérification des liens morts

- **Description** : vérifier que les liens externes cités dans la contribution répondent.
- **Valeur** : qualité perçue du site ; évite de publier des références déjà cassées.
- **Faisabilité** : moyenne. Action `lycheeverse/lychee-action`. Inconvénient : dépend du réseau, donc résultats parfois instables (*flaky*) ; à exécuter en avertissement non bloquant ou de manière planifiée (hebdomadaire) sur tout le site.

### 12. Anti-spam et limitation par contributeur

- **Description** : limiter le nombre de PR ouvertes simultanément par un même auteur, marquer les comptes très récents ou les premières contributions pour une relecture renforcée.
- **Valeur** : protège contre les vagues de spam automatisé.
- **Faisabilité** : moyenne. Requête à l'API GitHub (date de création du compte, PR ouvertes par l'auteur) depuis le workflow ; GitHub propose aussi une limitation des interactions pour les comptes récents.

### 13. Correction orthographique et grammaticale

- **Description** : signaler les fautes d'orthographe et de grammaire.
- **Valeur** : qualité éditoriale, moins de corrections manuelles en relecture.
- **Faisabilité** : moyenne. API LanguageTool (gratuite avec limites, ou auto-hébergée via Docker) ; nombreux faux positifs sur le vocabulaire technique, nécessite un dictionnaire personnalisé.

### 14. Vote communautaire

- **Description** : laisser la communauté voter (réactions 👍 sur la PR ou sur l'issue de proposition) pour prioriser la relecture.
- **Valeur** : met en avant les sujets attendus par la communauté.
- **Faisabilité** : moyenne. Lecture des réactions via l'API et tri des PR par score ; risque de manipulation, utile seulement à forte audience.

### 15. Analyse et scoring par IA

- **Description** : faire évaluer chaque contribution par un modèle de langage : pertinence pour la thématique, exactitude technique, ton, toxicité, détection de contenu généré, suggestions d'amélioration.
- **Valeur** : très forte à grande échelle (pré-relecture complète) ; s'appuie sur les *skills* de modération du dossier `skills/`.
- **Faisabilité** : faible à moyenne. Appel d'une API de LLM depuis le workflow : coût par contribution, clé d'API à protéger (inaccessible aux PR de forks), risque d'injection de prompt dans le contenu soumis, résultats non déterministes. À réserver à un avis consultatif, jamais bloquant.

### 16. Détection de plagiat

- **Description** : vérifier que le contenu n'est pas copié depuis un blog ou une documentation existante.
- **Valeur** : sécurité juridique (droit d'auteur) du site.
- **Faisabilité** : faible. Nécessite des API de recherche ou de détection payantes (Copyleaks…) ; alternative partielle : recherche manuelle de phrases caractéristiques par le modérateur.

## Skills pour agents IA

Pour faciliter la délégation des tâches de contribution et de modération à des assistants IA (Claude Code, Copilot, Cursor…), le dépôt maintient des **skills** dans le dossier [`skills/`](skills/). Chaque skill est un dossier en `kebab-case` contenant un `skill.md` (procédure à suivre) et les documents nécessaires à sa mise en œuvre.

| Skill | Rôle | Documents joints |
|---|---|---|
| [`contribuer-contenu`](skills/contribuer-contenu/skill.md) | Rédiger, anonymiser et soumettre un article ou une fiche réflexe | modèles d'article, de fiche et de fiche auteur |
| [`moderer-contribution`](skills/moderer-contribution/skill.md) | Trier, évaluer et répondre à une contribution avec les commandes GitOps | grille d'évaluation, modèles de réponse |

## Crédits

Projet réalisé dans le cadre du module *TRDE512 – Intégration continue* (EPSI, 2026-2027) par :

- **Arthur M.**
- **Simon G.**

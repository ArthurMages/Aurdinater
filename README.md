# Aurdinater

> Le carnet de bord communautaire des professionnels francophones de l'**infrastructure**, du **DevOps** et du **SRE**.

## Concept

**Aurdinater** est un site web **statique** et **communautaire** destiné aux administrateurs systèmes, ingénieurs DevOps, SRE et architectes cloud francophones.

Le constat de départ : les retours d'expérience terrain (un incident de production, une migration Kubernetes ratée puis réussie, un script Ansible qui sauve des heures…) restent souvent enfermés dans des wikis d'entreprise ou des fils Slack. Aurdinater veut leur offrir un espace public, relu par des pairs et versionné.

### Ce que l'on trouve sur le site

| Type de contenu | Description | Exemple |
|---|---|---|
| **Articles** | Retours d'expérience et tutoriels approfondis | « Migrer 200 VM vers Proxmox sans interruption » |
| **Fiches réflexes** | Procédures courtes et actionnables (runbooks) | « Disque plein sur un nœud Kubernetes : que faire ? » |
| **Profils contributeurs** | Page de présentation de chaque auteur et de ses contributions | `/auteurs/jdupont.html` |

Chaque contenu est classé par **catégorie** (`linux`, `cloud`, `kubernetes`, `reseau`, `securite`, `observabilite`, `automatisation`) et par **tags** libres.

### Principes

- **100 % statique** : pas de base de données ni de back-end. Le site est un ensemble de fichiers HTML générés à partir de fichiers Markdown versionnés dans ce dépôt.
- **Contributions asynchrones par Git** : chaque article est une *pull request*. Le site est régénéré et publié automatiquement par intégration continue à chaque fusion, à l'image de [Brown Bag Lunch](https://www.brownbaglunch.fr/).
- **Relecture par les pairs** : aucune contribution n'est publiée sans validation automatique puis humaine.
- **Ouvert et gratuit** : contenus sous licence CC BY-SA 4.0, code sous licence MIT.

### Public visé

- Professionnels de l'infra / DevOps / SRE souhaitant partager leur expérience ;
- Étudiants et juniors à la recherche de cas concrets ;
- Équipes cherchant une procédure éprouvée face à un incident.

## Maquette

Une maquette haute fidélité de la page d'accueil est disponible dans [`maquette/index.html`](maquette/index.html) (ouvrable directement dans un navigateur).

![Maquette de la page d'accueil d'Aurdinater](maquette/accueil.png)

Éléments clés de la maquette :

- **En-tête** avec accès direct au bouton *Contribuer* ;
- **Recherche** et **filtres par catégorie** ;
- **Fil des dernières publications** distinguant articles et fiches réflexes ;
- **Encart de contribution** rappelant le processus Git en 4 étapes ;
- **Pied de page** indiquant les licences et la génération par CI.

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

## Crédits

Projet réalisé dans le cadre du module *TRDE512 – Intégration continue* (EPSI, 2026-2027) par :

- **Arthur M.**
- **Simon G.**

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

## Crédits

Projet réalisé dans le cadre du module *TRDE512 – Intégration continue* (EPSI, 2026-2027) par :

- **Arthur M.**
- **Simon G.**

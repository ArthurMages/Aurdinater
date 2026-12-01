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
- **Dernières entrées**, autopsies et enquêtes mêlées ;
- **Panne de la semaine** mise en vitrine, avec sa frise chronologique ;
- **Baromètre des causes** et son verdict ;
- **Enquêtes ouvertes** classées par difficulté ;
- **Appel à contribution** rappelant le parcours Git.

### Page d'enquête — [`maquette/enquete.html`](maquette/enquete.html)

![Maquette d'une page d'enquête](maquette/enquete.png)

Le lecteur lit le dossier, déplie les indices un à un, formule son hypothèse puis révèle la solution. L'interactivité repose uniquement sur l'élément HTML natif `<details>` : ni JavaScript obligatoire, ni serveur.

> **Pas de back-office.** Chaque donnée affichée est calculée au moment de la génération à partir des fichiers du dépôt (front matter des autopsies, liste des témoins). Le site ne collecte rien sur ses lecteurs : pas de compteur de vues, pas de score de résolution.

## Processus de contribution

Il n'existe **aucun back-office** : le dépôt Git est la seule source de vérité. Toute contribution, de l'autopsie complète au simple « j'ai vécu ça », est une modification de fichiers proposée par pull request, validée par la CI, relue par un pair puis publiée automatiquement à la fusion sur `main`.

### Organisation des contenus

```text
content/
├── autopsies/                         # Post-mortems d'incidents (salle 🩻)
│   └── 2026-11-20-certificat-racine-expire.md
├── enquetes/                          # Enquêtes à résoudre (salle 🕵️)
│   └── cluster-redemarre-3h17.md
├── auteurs/                           # Une fiche YAML par contributeur
│   └── jdupont.yml
└── images/                            # Schémas et captures (500 Ko max)
```

Une **autopsie** est un fichier Markdown précédé d'un en-tête YAML (*front matter*) :

```markdown
---
title: "Le 31 décembre à 23 h 58, le certificat racine a expiré"
type: autopsie
author: jdupont               # = nom du fichier dans content/auteurs/
date: 2026-11-20              # date de publication
cause: certificat             # cause racine, voir la liste dans site.yml
severite: 1                   # 1 (SEV-1, critique) à 4 (SEV-4, mineure)
duree: 252                    # minutes d'indisponibilité
tags: [pki, mtls, kubernetes]
summary: "Une PKI interne oubliée, 340 microservices en mTLS et un réveillon en salle de crise."
temoins: [kbernard, lmartin]  # « J'ai vécu ça » (facultatif)
---

## Contexte
## Chronologie
## Impact
## Cause racine
## Ce qui nous a sauvés
## Actions correctives
```

Une **enquête** suit le même principe ; le générateur transforme automatiquement chaque section `## Indice …` en bloc dépliable et cache la section `## Solution` :

```markdown
---
title: "Le cluster qui redémarrait à 3 h 17"
type: enquete
author: lmartin
date: 2026-11-25
cause: stockage
difficulte: 3                 # 1 à 3 loupes
tags: [kubernetes, cron]
summary: "Chaque nuit à 3 h 17, les pods redémarrent en cascade. Pourquoi ?"
source: 2026-11-20-evictions-nocturnes   # facultatif : autopsie d'origine
---

## Le dossier
## Indice 1 – Les événements Kubernetes
## Indice 2 – L'espace disque des nœuds
## Solution
```

Les **causes racines** autorisées sont `dns`, `certificat`, `stockage`, `configuration`, `deploiement`, `dependance`, `capacite`, `reseau`, `materiel` et `securite`. Elles alimentent le baromètre.

### Processus 1 – Exposer une panne : fork et pull request

Le parcours de référence pour une nouvelle autopsie ou une nouvelle enquête.

```mermaid
flowchart LR
    A[Fork du dépôt] --> B[Branche contrib/slug]
    B --> C[Autopsie ou enquête + fiche auteur]
    C --> D[Pull request]
    D --> E{CI : anonymat, format, doublons}
    E -- échec --> C
    E -- succès --> F[Relecture par un conservateur]
    F -- /corriger --> C
    F -- /approuver puis /publier --> G[Fusion sur main]
    G --> H[Musée régénéré sur GitHub Pages]
```

1. **Forker** `ArthurMages/Aurdinater` puis créer une branche `contrib/<slug>` :
   ```bash
   git clone https://github.com/<votre-compte>/Aurdinater.git
   cd Aurdinater
   git switch -c contrib/certificat-racine-expire
   ```
2. Ajouter le fichier dans `content/autopsies/AAAA-MM-JJ-<slug>.md` ou `content/enquetes/<slug>.md` et, pour une première contribution, sa fiche `content/auteurs/<login>.yml`. Des modèles sont fournis dans [`skills/contribuer-contenu/`](skills/contribuer-contenu/).
3. Vérifier localement : `python scripts/validate.py` puis `python scripts/build.py`.
4. Committer (`content: ajoute l'autopsie « … »`), pousser et ouvrir une **pull request** avec le modèle proposé.
5. La CI publie son rapport en commentaire ; un **conservateur** (modérateur) relit et pilote la suite par commandes GitOps.

### Processus 2 – « J'ai vécu ça » : témoigner en une ligne

La micro-contribution du musée, pensée comme une **première contribution open source** :

1. Sur une autopsie du site, cliquer sur **« J'ai vécu ça »** : le lien ouvre l'éditeur web de GitHub sur le fichier source.
2. Ajouter son identifiant GitHub dans la liste `temoins` du front matter.
3. Valider : GitHub crée seul le fork, la branche et la pull request.
4. La CI vérifie que la PR ne modifie que ce champ et que le témoin ajouté est bien l'auteur de la PR ; un conservateur fusionne. Le compteur de témoins et le total du site sont recalculés à la génération suivante.

Le même bouton d'édition, **« Proposer une modification »**, sert à corriger une coquille ou à compléter une autopsie.

### Processus 3 – Transformer une autopsie en enquête

Toute autopsie publiée peut devenir un jeu : un contributeur crée une enquête dont le champ `source` pointe vers l'autopsie d'origine. Il découpe le récit en dossier, indices et solution. Le site relie automatiquement les deux pages (« tirée de l'autopsie… » / « jouer l'enquête »). Ce processus permet à quelqu'un qui n'a pas vécu la panne de contribuer quand même, et à l'auteur original d'être crédité.

### Processus 4 – Déposer une panne sans Git

Pour qui ne pratique pas Git, le **formulaire d'issue « Exposer une panne »** demande le type (autopsie ou enquête), le titre, la cause, la gravité ou la difficulté, la durée, le résumé et le récit en Markdown.

1. Le contributeur remplit le formulaire ; l'issue reçoit le label `proposition`.
2. Un conservateur l'aide à anonymiser et structurer le récit dans les commentaires.
3. Le conservateur tape `/convertir` : un workflow génère le fichier, le commite **au nom de l'auteur de l'issue** et ouvre la pull request.
4. La PR suit le circuit habituel.

### Commandes GitOps

La relecture se pilote **depuis les commentaires** des pull requests et des issues. Un workflow GitHub Actions lit chaque commentaire, vérifie que son auteur figure dans `.github/MODERATEURS` (les conservateurs) et exécute l'action :

| Commande | Où | Effet |
|---|---|---|
| `/relire` | PR | Le conservateur s'assigne la relecture (label `en-relecture`) |
| `/approuver` | PR | Approuve la contribution (label `approuve`) |
| `/corriger <motif>` | PR | Demande des modifications (label `a-corriger`) et poste le motif |
| `/publier` | PR | Fusionne si la PR est approuvée et la CI verte, puis relance la publication |
| `/refuser <motif>` | PR / issue | Ferme avec un refus motivé |
| `/convertir` | Issue | Transforme une proposition (processus 4) en pull request |
| `/aide` | partout | Rappelle les commandes et les règles (ouverte à tous) |

### Règles de contribution

- **Blameless** : on décrit des systèmes et des décisions, jamais des personnes fautives. Aucun nom de collègue, de client ou d'entreprise.
- **Anonymat technique** : ni secret, ni adresse IP interne (utiliser `192.0.2.0/24`), ni nom d'hôte réel.
- Récit **vécu** ou scénario **plausible et vérifié** ; contenus originaux en français.
- Une panne = une pull request.
- Contenus publiés sous licence **CC BY-SA 4.0**. Détail dans [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Génération du site

Le site est produit par un **générateur Python maison** (`scripts/build.py`) basé sur [Python-Markdown](https://python-markdown.github.io/) et [Jinja2](https://jinja.palletsprojects.com/). Ce choix plutôt qu'un générateur existant (Hugo, Jekyll) permet de lire exactement la structure de contenus décrite plus haut et de partager le code de lecture avec le script de validation des contributions.

```text
content/*.md ──► scripts/contenus.py ──► scripts/build.py ──► public/
 (Markdown +       (lecture du front       (Markdown → HTML,     (site statique
  front matter)     matter, auteurs)        gabarits Jinja2)      prêt à publier)
```

| Élément | Rôle |
|---|---|
| `site.yml` | Titre, URL, dépôt, causes racines et niveaux de gravité autorisés |
| `scripts/contenus.py` | Lecture des autopsies, enquêtes et auteurs (partagé avec la validation) |
| `scripts/build.py` | Génération de l'accueil, des salles, des pages d'autopsie et d'enquête, du baromètre et des pages de cause et d'auteur |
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

### Ce qui est calculé à la génération

Sans back-office, tout ce qui semble « dynamique » est calculé par `build.py` à chaque publication :

- les **compteurs** de l'accueil (autopsies, heures d'indisponibilité, enquêtes, témoins) ;
- le **baromètre** : nombre d'autopsies et minutes d'indisponibilité cumulées par cause racine ;
- les **liens croisés** entre une enquête et son autopsie `source` ;
- la transformation des sections `## Indice …` et `## Solution` en blocs `<details>` dépliables, qui fonctionnent sans JavaScript ;
- les liens **« J'ai vécu ça »** et **« Proposer une modification »** vers l'éditeur web de GitHub.

Les pages de cause ne listent que les autopsies : y afficher les enquêtes révélerait leur solution.

> Les contenus initiaux du dépôt sont des **exemples rédigés par l'équipe** à partir de pannes classiques, pour illustrer les formats.

### Expérience utilisateur, accessibilité et performance

| Domaine | Choix |
|---|---|
| **Navigation** | Entrées de liste entièrement cliquables, page courante signalée (`aria-current`), « Dans la même salle » en bas de chaque autopsie, liens croisés autopsie ↔ enquête |
| **Salles** | Filtres par cause (autopsies) ou difficulté (enquêtes) et tri par date, gravité, durée ou témoins ; quelques lignes de JavaScript en amélioration progressive : sans JS, la liste complète reste affichée |
| **Enquêtes** | Indices et solution en `<details>` natifs ; champ « Votre hypothèse » local, jamais envoyé ni enregistré |
| **Mobile** | Mise en page fluide, en-tête et compteurs qui passent à la ligne, tableaux et blocs de code défilants |
| **Accessibilité** | Lien d'évitement, focus clavier visible, contrastes ≥ 4,5:1 (WCAG AA) vérifiés, `lang="fr"`, tableaux avec légende et en-têtes, gravité et difficulté écrites en toutes lettres, `prefers-reduced-motion` respecté |
| **Apparence** | Interface sobre sans emojis : listes séparées par des filets, thèmes clair et sombre selon le réglage du système, polices du système, couleur d'alerte réservée à la gravité et au baromètre |
| **Performance** | Aucune police web, aucune image sur les pages, aucune bibliothèque : une feuille de style de quelques Ko, versionnée par empreinte (`style.css?v=…`) pour être rechargée dès qu'elle change |
| **Référencement et partage** | Titres et descriptions par page, URL canonique, balises Open Graph, favicon SVG, `sitemap.xml`, `robots.txt` et flux **Atom** (`feed.xml`) des nouvelles pannes, qui ne révèle jamais la cause d'une enquête |
| **Vie privée** | Aucun traceur, aucun cookie, aucune mesure d'audience : cohérent avec l'absence de back-office |

## Publication continue

```mermaid
flowchart LR
    A[Push / fusion sur main] --> B[Workflow deploy.yml]
    B --> C[Tests pytest + validate.py]
    C --> D[scripts/build.py → public/]
    D --> E[Branche gh-pages]
    E --> F[GitHub Pages]
```

Le workflow [`deploy.yml`](.github/workflows/deploy.yml) s'exécute à chaque modification de `main` (et manuellement) :

1. **Prépare l'environnement** : Python 3.12 et dépendances figées (`requirements-dev.txt`), avec cache pip ;
2. **Teste** le générateur (`pytest`) et **valide** l'ensemble des contenus (`validate.py`) : un générateur cassé ou un contenu non conforme ne publie rien ;
3. **Génère** le site dans le répertoire `public/` ;
4. **Publie** ce répertoire sur la branche dédiée **`gh-pages`** (historique écrasé à chaque publication pour garder le dépôt léger).

**GitHub Pages** est configuré (*Settings → Pages*) pour servir la racine de la branche `gh-pages`. Le site est en ligne à l'adresse <https://arthurmages.github.io/Aurdinater/> environ une minute après chaque fusion.

## Modération des contributions

En cas d'afflux de contributions, la relecture humaine des conservateurs devient le goulot d'étranglement. L'objectif est qu'ils ne reçoivent **que des contributions déjà conformes, anonymes et triées**. Les options ci-dessous sont classées par **priorité décroissante** (rapport valeur / effort).

| # | Option | Valeur | Faisabilité |
|---|---|---|---|
| 1 | Validation du format et des métadonnées | ★★★ | Élevée |
| 2 | Détection de secrets et de données sensibles | ★★★ | Élevée |
| 3 | Contrôle du périmètre de la pull request | ★★★ | Élevée |
| 4 | Test de génération du site | ★★★ | Élevée |
| 5 | Protection de branche et relecture obligatoire | ★★★ | Élevée |
| 6 | Contrôle des témoignages « J'ai vécu ça » | ★★★ | Élevée |
| 7 | Filtrage du contenu indésirable | ★★☆ | Élevée |
| 8 | Détection des récits accusateurs (blameless) | ★★☆ | Moyenne |
| 9 | Étiquetage automatique | ★★☆ | Élevée |
| 10 | Rapport de validation et score de qualité | ★★☆ | Moyenne |
| 11 | Détection de doublons | ★★☆ | Moyenne |
| 12 | Commandes GitOps de modération | ★★☆ | Moyenne |
| 13 | Vérification des liens morts | ★★☆ | Moyenne |
| 14 | Anti-spam et limitation par contributeur | ★☆☆ | Moyenne |
| 15 | Correction orthographique et grammaticale | ★☆☆ | Moyenne |
| 16 | Vote communautaire | ★☆☆ | Moyenne |
| 17 | Analyse et scoring par IA | ★★☆ | Faible |
| 18 | Détection de plagiat | ★☆☆ | Faible |

### Bilan de l'implémentation

Les pré-traitements ont été intégrés **par ordre de priorité**. Ils sont exécutés par [`scripts/validate.py`](scripts/validate.py) dans le workflow [`validation.yml`](.github/workflows/validation.yml) sur chaque pull request, et avant chaque publication dans [`deploy.yml`](.github/workflows/deploy.yml).

| # | Option | Statut | Implémentation |
|---|---|---|---|
| 1 | Format et métadonnées | ✅ Intégré | `controle_format.py` (bloquant) |
| 2 | Secrets et données sensibles | ✅ Intégré | `controle_securite.py` : clés privées, jetons AWS/GitHub/Slack/Google, JWT, mots de passe, IP RFC 1918 (bloquant), e-mails (avertissement) |
| 3 | Périmètre de la PR | ✅ Intégré | `--perimetre` pour les non-conservateurs ; liste des conservateurs lue sur `main`, jamais dans la PR |
| 4 | Test de génération | ✅ Intégré | `build.py` exécuté sur chaque PR, aperçu du site conservé en artefact 7 jours |
| 5 | Protection de branche | ✅ Intégré | `main` : pull request et résolution des conversations obligatoires, force-push et suppression interdits ; `CODEOWNERS` désigne les relecteurs. L'approbation et la CI verte sont exigées par `/publier` plutôt que par un check obligatoire, que les PR ouvertes par `/convertir` ne peuvent pas porter |
| 6 | Témoignages « J'ai vécu ça » | ✅ Intégré | `controle_temoins.py` : comparaison avec `main`, un seul identifiant, celui de l'auteur de la PR ; label `temoignage` |
| 7 | Filtrage du contenu indésirable | ✅ Intégré | `mots_interdits.txt`, liens raccourcis (bloquant), affiliation et excès de liens (avertissement), images (format, poids, SVG) |
| 8 | Récits accusateurs | ✅ Intégré | `controle_blameless.py` + `expressions_accusatrices.txt`, mentions `@login` (avertissement, hors blocs de code) |
| 9 | Étiquetage automatique | ✅ Intégré | labels `autopsie`, `enquete`, `temoignage`, `site`, `ci-ok`/`ci-echec` calculés par `validate.py --labels` |
| 10 | Rapport et score de qualité | ✅ Intégré | rapport Markdown commenté sur la PR par `rapport-pr.yml` (`workflow_run`), score /100 |
| 11 | Doublons | ✅ Intégré | `controle_qualite.py` : slug (bloquant), titres `difflib` et textes Jaccard 5-grammes (avertissement) |
| 12 | Commandes GitOps | ✅ Intégré | `gitops.yml` + `.github/scripts/gitops.js` : `/relire`, `/approuver`, `/corriger`, `/publier`, `/refuser`, `/convertir`, `/aide` |
| 13 | Liens morts | ❌ Non intégré | voir ci-dessous |
| 14 | Anti-spam | ⚠️ Partiel | voir ci-dessous |
| 15 | Orthographe | ❌ Non intégré | voir ci-dessous |
| 16 | Vote communautaire | ❌ Non intégré | voir ci-dessous |
| 17 | Analyse par IA | ⚠️ Partiel | voir ci-dessous |
| 18 | Plagiat | ❌ Non intégré | voir ci-dessous |

**Pourquoi certaines options ne sont pas (ou pas entièrement) intégrées :**

- **13. Liens morts** : la vérification dépend de sites tiers. Un site temporairement indisponible ferait échouer la PR d'un contributeur qui n'y est pour rien, et des tests non déterministes vont à l'encontre des bonnes pratiques du pipeline. Les récits contiennent aussi peu de liens. Piste retenue : un workflow planifié hebdomadaire et non bloquant (`lycheeverse/lychee-action`) qui ouvrirait une issue de maintenance.
- **14. Anti-spam** : le contrôle du périmètre, le filtrage et la vérification des témoignages bloquent déjà les abus les plus probables. La limitation par compte demanderait des appels d'API supplémentaires et des seuils arbitraires, injustifiés au volume actuel. En cas de vague de spam, la **limitation des interactions** native de GitHub (comptes récents) s'active en un clic.
- **15. Orthographe** : LanguageTool impose d'envoyer les récits à un service tiers (ou d'héberger un conteneur Java lourd dans chaque exécution de CI). Le vocabulaire technique (`kubelet`, `resolv.conf`, `mTLS`) produit de nombreux faux positifs. Le coût et le bruit dépassent le gain : la relecture humaine suffit.
- **16. Vote communautaire** : sans back-office, un vote ne peut passer que par les réactions GitHub, faciles à manipuler et sans intérêt à faible audience. Les **témoins** jouent déjà le rôle d'un signal communautaire, vérifié et versionné.
- **17. Analyse par IA** : un appel automatique à un LLM depuis la CI impose une clé d'API, que GitHub refuse à juste titre d'exposer aux PR issues de forks. Il ajoute aussi un coût par contribution, un risque d'**injection de prompt** cachée dans le récit et des résultats non déterministes. Nous fournissons à la place les **skills** du dossier `skills/`, que les conservateurs utilisent avec leur propre assistant pour une pré-relecture consultative.
- **18. Plagiat** : les API de détection sont payantes et transmettent les contenus à un tiers. Les récits étant vécus et très contextualisés, le risque est faible ; la détection interne de doublons couvre le cas d'une copie d'un contenu déjà exposé.

### 1. Validation du format et des métadonnées

- **Description** : vérifier que chaque fichier respecte les conventions : emplacement, nom en `kebab-case`, front matter YAML valide, champs obligatoires, **cause racine** connue, **gravité** (1 à 4) et **durée** cohérentes, **difficulté** (1 à 3), sections obligatoires (`Chronologie`, `Cause racine`, `Actions` pour une autopsie ; `Indice` et `Solution` pour une enquête), autopsie `source` existante, auteur existant, longueurs.
- **Valeur** : élimine la majorité des allers-retours de relecture (« il manque la cause racine », « l'enquête n'a pas de solution »). Le contributeur est corrigé en quelques secondes par la CI au lieu d'attendre un humain.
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

### 6. Contrôle des témoignages « J'ai vécu ça »

- **Description** : reconnaître automatiquement une PR de témoignage (processus 2) et vérifier qu'elle ne modifie **que** le champ `temoins` d'une autopsie, qu'elle n'ajoute **qu'un seul** identifiant, que cet identifiant est **celui de l'auteur de la PR** et qu'il n'est pas déjà présent.
- **Valeur** : les témoignages seront de loin les contributions les plus nombreuses. Les vérifier automatiquement les rend triviaux à fusionner, voire fusionnables sans relecture humaine. Empêche aussi de gonfler un compteur au nom d'autres personnes.
- **Faisabilité** : élevée. Comparaison du front matter avant/après (`git show origin/main:<fichier>`) dans le script de validation, auteur de la PR transmis par le workflow ; label `temoignage` posé automatiquement.

### 7. Filtrage du contenu indésirable

- **Description** : rejeter ou signaler les contenus contenant des termes injurieux ou discriminants, des liens raccourcis (`bit.ly`…), un nombre anormal de liens externes ou des liens d'affiliation.
- **Valeur** : bloque automatiquement le spam et la publicité déguisée, première cause de pollution des sites ouverts aux contributions.
- **Faisabilité** : élevée. Liste de motifs maintenue dans le dépôt (`scripts/mots_interdits.txt`), comptage des liens dans le Markdown.

### 8. Détection des récits accusateurs (blameless)

- **Description** : repérer les formulations qui désignent un coupable (« c'est la faute de », « le stagiaire a », « incompétence »…) ou citent des personnes (mentions `@login` dans le récit, prénoms associés à une erreur).
- **Valeur** : la culture *blameless* est l'identité du site ; sans elle, les contributeurs n'oseront plus raconter leurs pannes. Le signalement automatique attire l'attention du conservateur sur les passages à reformuler.
- **Faisabilité** : moyenne. Liste d'expressions maintenue dans le dépôt (`scripts/expressions_accusatrices.txt`) ; uniquement en **avertissement**, car le contexte compte (une citation, une négation). Une détection fine des noms propres demanderait un modèle de reconnaissance d'entités nommées (spaCy), plus lourd.

### 9. Étiquetage automatique

- **Description** : ajouter automatiquement des labels sur la PR selon le type (`autopsie`, `enquete`, `temoignage`), la cause racine, la taille ou le statut de validation.
- **Valeur** : permet aux modérateurs spécialisés (ex. : expert réseau pour les pannes DNS) de filtrer les PR qui les concernent et de prioriser.
- **Faisabilité** : élevée. Action officielle `actions/labeler` (labels selon les chemins) et appel à l'API GitHub depuis le workflow pour les labels de statut.

### 10. Rapport de validation et score de qualité

- **Description** : publier en commentaire de la PR un rapport lisible (erreurs, avertissements) et un **score indicatif** basé sur des critères objectifs : longueur, structure en sections, présence de blocs de code, résumé, tags.
- **Valeur** : le modérateur voit d'un coup d'œil l'état de la contribution et peut traiter en priorité les meilleures ; le contributeur sait quoi corriger.
- **Faisabilité** : moyenne. Le script de validation produit un rapport Markdown (`$GITHUB_STEP_SUMMARY`). Le poster en commentaire depuis une PR issue d'un fork nécessite un workflow `workflow_run` séparé pour des raisons de sécurité des jetons.

### 11. Détection de doublons

- **Description** : comparer le titre et le contenu d'une contribution aux contenus existants pour détecter les doublons ou les quasi-copies.
- **Valeur** : évite au modérateur de devoir connaître tout le catalogue par cœur ; limite les contenus redondants. Une même panne racontée deux fois peut aussi devenir un témoignage plutôt qu'une nouvelle autopsie.
- **Faisabilité** : moyenne. Slugs identiques (trivial) ; similarité des titres (`difflib`) et du texte (indice de Jaccard sur des *n-grammes*) en Python, sans dépendance externe.

### 12. Commandes GitOps de modération

- **Description** : piloter le cycle de relecture par des commentaires (`/approuver`, `/corriger`, `/publier`…), réservés aux modérateurs (voir *Commandes GitOps*).
- **Valeur** : actions standardisées, traçables dans l'historique de la PR, utilisables depuis un mobile ; messages de refus homogènes grâce aux modèles de réponse.
- **Faisabilité** : moyenne. Workflow déclenché par `issue_comment`, vérification de l'auteur dans `.github/MODERATEURS`, actions via `actions/github-script`.

### 13. Vérification des liens morts

- **Description** : vérifier que les liens externes cités dans la contribution répondent.
- **Valeur** : qualité perçue du site ; évite de publier des références déjà cassées.
- **Faisabilité** : moyenne. Action `lycheeverse/lychee-action`. Inconvénient : dépend du réseau, donc résultats parfois instables (*flaky*) ; à exécuter en avertissement non bloquant ou de manière planifiée (hebdomadaire) sur tout le site.

### 14. Anti-spam et limitation par contributeur

- **Description** : limiter le nombre de PR ouvertes simultanément par un même auteur, marquer les comptes très récents ou les premières contributions pour une relecture renforcée.
- **Valeur** : protège contre les vagues de spam automatisé.
- **Faisabilité** : moyenne. Requête à l'API GitHub (date de création du compte, PR ouvertes par l'auteur) depuis le workflow ; GitHub propose aussi une limitation des interactions pour les comptes récents.

### 15. Correction orthographique et grammaticale

- **Description** : signaler les fautes d'orthographe et de grammaire.
- **Valeur** : qualité éditoriale, moins de corrections manuelles en relecture.
- **Faisabilité** : moyenne. API LanguageTool (gratuite avec limites, ou auto-hébergée via Docker) ; nombreux faux positifs sur le vocabulaire technique, nécessite un dictionnaire personnalisé.

### 16. Vote communautaire

- **Description** : laisser la communauté voter (réactions 👍 sur la PR ou sur l'issue de proposition) pour prioriser la relecture.
- **Valeur** : met en avant les sujets attendus par la communauté.
- **Faisabilité** : moyenne. Lecture des réactions via l'API et tri des PR par score ; risque de manipulation, utile seulement à forte audience.

### 17. Analyse et scoring par IA

- **Description** : faire évaluer chaque contribution par un modèle de langage : pertinence pour la thématique, exactitude technique, ton, toxicité, détection de contenu généré, suggestions d'amélioration.
- **Valeur** : très forte à grande échelle (pré-relecture complète) ; s'appuie sur les *skills* de modération du dossier `skills/`.
- **Faisabilité** : faible à moyenne. Appel d'une API de LLM depuis le workflow : coût par contribution, clé d'API à protéger (inaccessible aux PR de forks), risque d'injection de prompt dans le contenu soumis, résultats non déterministes. À réserver à un avis consultatif, jamais bloquant.

### 18. Détection de plagiat

- **Description** : vérifier que le contenu n'est pas copié depuis un blog ou une documentation existante.
- **Valeur** : sécurité juridique (droit d'auteur) du site.
- **Faisabilité** : faible. Nécessite des API de recherche ou de détection payantes (Copyleaks…) ; alternative partielle : recherche manuelle de phrases caractéristiques par le modérateur.

## Skills pour agents IA

Pour faciliter la délégation des tâches de contribution et de modération à des assistants IA (Claude Code, Copilot, Cursor…), le dépôt maintient des **skills** dans le dossier [`skills/`](skills/). Chaque skill est un dossier en `kebab-case` contenant un `skill.md` (procédure à suivre) et les documents nécessaires à sa mise en œuvre.

| Skill | Rôle | Documents joints |
|---|---|---|
| [`contribuer-contenu`](skills/contribuer-contenu/skill.md) | Recueillir, rendre blameless, anonymiser et soumettre une autopsie ; témoigner « J'ai vécu ça » | modèles d'autopsie, d'enquête et de fiche auteur |
| [`transformer-en-enquete`](skills/transformer-en-enquete/skill.md) | Transformer une autopsie publiée en enquête jouable (processus 3) | règles de jouabilité et de difficulté |
| [`moderer-contribution`](skills/moderer-contribution/skill.md) | Trier, évaluer et répondre à une contribution avec les commandes GitOps | grille d'évaluation, modèles de réponse |

## Présentation orale

Le support de la présentation du 17/12 est dans [`presentation/`](presentation/) (format Marp, exportable en PDF).

## Crédits

Projet réalisé dans le cadre du module *TRDE512 – Intégration continue* (EPSI, 2026-2027) par :

- **Arthur M.**
- **Simon G.**

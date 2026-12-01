---
marp: true
theme: default
paginate: true
backgroundColor: "#0d1117"
color: "#e6ebf1"
style: |
  section { font-family: "Segoe UI", system-ui, sans-serif; font-size: 26px; }
  h1, h2 { color: #ffb340; font-family: Georgia, serif; font-weight: 400; }
  strong { color: #ff5f56; }
  code { background: #151b24; color: #ffb340; }
  a { color: #3ccf91; }
  table { font-size: 20px; }
  footer { color: #8d9aab; }
footer: "Aurdinater · TRDE512 Intégration continue · Arthur M. & Simon G."
---

<!-- _paginate: false -->

# Aurdinater
## Le musée des pannes de prod

Toutes les prods tombent. Ici, on raconte comment.

**Arthur M. · Simon G.** — EPSI 2026-2027

🌐 arthurmages.github.io/Aurdinater · 🐙 github.com/ArthurMages/Aurdinater

<!-- Orateur : Arthur -->

---

## 1. Le sujet : un musée des pannes

- Les pannes de production sont la meilleure école… mais leurs post-mortems restent **dans des wikis internes**.
- Aurdinater les expose publiquement, **anonymes et sans coupable** (*blameless*).

| Salle | Contenu |
|---|---|
| 🩻 **Autopsies** | Incidents réels : chronologie, impact, cause racine, actions |
| 🕵️ **Enquêtes** | Pannes à résoudre **indice par indice**, solution cachée |
| 📊 **Baromètre** | Classement des causes racines (« c'est encore le DNS ») |

Public : SRE, DevOps, admins, juniors qui veulent s'entraîner au diagnostic.

<!-- Orateur : Arthur -->

---

## Un site 100 % statique, sans back-office

- Contenus = fichiers **Markdown + front matter YAML** dans le dépôt Git
- Tout ce qui semble dynamique est **calculé à la génération** :
  compteurs, baromètre, témoins, liens autopsie ↔ enquête
- Indices et solution : élément HTML natif `<details>`, **zéro JavaScript requis**
- Le site ne collecte **rien** sur ses visiteurs

![bg right:38% fit](../maquette/enquete.png)

<!-- Orateur : Arthur -->

---

## 2. Processus de contribution

| # | Processus | Pour qui ? |
|---|---|---|
| 1 | **Fork + pull request** : autopsie ou enquête | Contributeurs à l'aise avec Git |
| 2 | **« 🙋 J'ai vécu ça »** : ajouter son login dans `temoins` via l'éditeur GitHub | Tout le monde : *première contribution open source* |
| 3 | **Autopsie → enquête** : champ `source`, l'auteur d'origine est crédité | Formateurs, animateurs de game days |
| 4 | **Formulaire d'issue** puis `/convertir` par un conservateur | Personnes qui ne pratiquent pas Git |

<!-- Orateur : Simon -->

---

## Une relecture pilotée par commandes GitOps

```text
/relire   /approuver   /corriger <motif>   /publier   /refuser <motif>   /convertir   /aide
```

- Tapées **en commentaire** de PR ou d'issue
- Réservées aux **conservateurs** listés dans `.github/MODERATEURS` (lu sur `main`, jamais dans la PR)
- `/publier` ne fusionne que si la PR est **approuvée** et la **CI verte**, puis relance le déploiement
- `/convertir` commite **au nom de l'auteur de l'issue** et ouvre la PR

<!-- Orateur : Simon -->

---

## 3. Pré-traitements : 12 intégrés sur 18

| ✅ Intégrés (par priorité) | ❌ / ⚠️ Écartés ou partiels |
|---|---|
| Format, sections, gravité, cause | Liens morts : non déterministe |
| Secrets, IP internes | Anti-spam : limitation native GitHub suffit |
| Périmètre de la PR | Orthographe : tiers + faux positifs |
| Test de génération + aperçu | Vote : les témoins jouent ce rôle |
| Protection de `main` | IA : clé inaccessible aux forks, injection de prompt → **skills** |
| **Témoignages vérifiés** | Plagiat : API payantes |
| Filtrage, **récits accusateurs** | |
| Labels, rapport commenté, score, doublons, GitOps | |

<!-- Orateur : Simon -->

---

## Exemple : un témoignage vérifié automatiquement

1. Le visiteur clique **🙋 J'ai vécu ça** → éditeur GitHub → PR d'une ligne
2. `controle_temoins.py` compare avec `main` :
   - un **seul** identifiant ajouté ?
   - est-ce **celui de l'auteur de la PR** ?
   - rien d'autre n'a changé ?
3. Label `temoignage` + rapport ✅ → le conservateur tape `/publier`

> Les contributions les plus nombreuses deviennent les plus rapides à modérer.

<!-- Orateur : Simon -->

---

## 4. Pipeline et technologie de génération

```text
PR ──► validation.yml ──► validate.py · pytest · build.py ──► rapport-pr.yml (commentaire + labels)
                                                     │
main ──► deploy.yml ──► tests · validation · build.py → public/ ──► branche gh-pages ──► GitHub Pages
```

- Générateur **Python maison** (Markdown + Jinja2) : lit exactement notre structure et partage son code avec la validation
- **76 tests** `pytest`, dépendances figées, cache pip
- Déploiement ≈ 1 min après chaque fusion

<!-- Orateur : Arthur -->

---

## Difficultés rencontrées et solutions

| Difficulté | Solution |
|---|---|
| Commenter une PR **issue d'un fork** sans exposer de jeton en écriture | Workflow séparé `workflow_run` qui ne lit qu'un **artefact**, traité comme non fiable |
| Une fusion ou une PR faite avec `GITHUB_TOKEN` **ne déclenche pas** d'autre workflow | `/publier` relance `deploy.yml` (`workflow_dispatch`) ; `/convertir` valide lui-même et pose `ci-ok` |
| Rapport de PR **vide** au premier essai (mauvais nom de fichier) | Issue #19, correctif, relance du run |
| Enquêtes **divulguées** par les pages de cause | Pages de cause limitées aux autopsies, cause masquée sur les cartes |
| Accents et chemins entre **Windows** et Ubuntu (CI) | UTF-8 explicite partout, liens relatifs, tests en CI |

<!-- Orateur : Arthur -->

---

<!-- _paginate: false -->

# Merci !

**Exposez votre plus belle panne** 🩻
github.com/ArthurMages/Aurdinater

Questions ?

<!-- Orateurs : Arthur et Simon -->

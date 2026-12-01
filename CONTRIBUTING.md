# Contribuer au musée des pannes

Merci de vouloir exposer une panne ! Ce guide résume les règles à connaître avant d'ouvrir une pull request. Les processus sont décrits dans la section *Processus de contribution* du [README](README.md). Il n'y a pas de back-office : **tout passe par Git**.

## Quatre façons de contribuer

| Je veux… | Je fais… |
|---|---|
| Raconter une panne que j'ai vécue | une **autopsie** dans `content/autopsies/` (fork + PR) |
| Créer un jeu d'entraînement | une **enquête** dans `content/enquetes/`, éventuellement tirée d'une autopsie (`source`) |
| Dire « moi aussi » | bouton **🙋 J'ai vécu ça** sur l'autopsie : j'ajoute mon login dans `temoins` |
| Proposer sans Git | le formulaire [« Exposer une panne »](../../issues/new?template=exposer-panne.yml) |

## Format attendu

| Élément | Règle |
|---|---|
| Autopsie | `content/autopsies/AAAA-MM-JJ-<slug>.md`, sections `Chronologie`, `Cause racine` et `Actions` obligatoires |
| Enquête | `content/enquetes/<slug>.md`, au moins une section `## Indice …` et une section `## Solution` |
| Slug et tags | minuscules, chiffres et tirets (`kebab-case`), 5 tags maximum |
| Champs communs | `title`, `type`, `author`, `date`, `cause`, `summary` |
| Autopsie | `severite` (1 à 4), `duree` (minutes), `temoins` facultatif |
| Enquête | `difficulte` (1 à 3), `source` facultatif (nom de fichier d'une autopsie existante, sans `.md`) |
| Causes | `dns`, `certificat`, `stockage`, `configuration`, `deploiement`, `dependance`, `capacite`, `reseau`, `materiel`, `securite` |
| Longueur | autopsie : 300 à 5 000 mots · enquête : 150 à 3 000 mots |
| Auteur | `content/auteurs/<login-github>.yml` (`name`, `github`, `bio`) |
| Images | `content/images/`, PNG/JPG/SVG/WebP, 500 Ko max |

## Blameless et anonyme

- On raconte ce que **le système** a fait et quelles **décisions** ont été prises avec les informations disponibles, jamais qui « a fauté ».
- Aucun nom de collègue, de client, d'entreprise ou de produit interne.
- Aucun secret, aucune adresse IP interne (utilisez `192.0.2.0/24`), aucun nom d'hôte réel. La CI bloque les cas évidents, mais la responsabilité reste la vôtre : **l'historique Git est public**.

## Ce qui est refusé

- Récit inventé présenté comme vécu, contenu copié ;
- Promotion d'un produit ou d'un service ;
- Moqueries envers une équipe, une entreprise ou une personne ;
- Témoignage ajouté au nom de quelqu'un d'autre.

## Vérifier localement

```bash
pip install -r requirements-dev.txt
python scripts/validate.py      # mêmes contrôles que la CI
python scripts/build.py         # génère le musée dans public/
python -m http.server -d public # aperçu sur http://localhost:8000
```

## Messages de commit

Format `<type>: <description>` avec `content`, `fix`, `docs`, `feat`, `ci`, `test` ou `chore`.
Exemples : `content: ajoute l'autopsie « Certificat racine expiré »`, `content: témoigne sur « TTL de 86 400 s »`.

## Licence

En ouvrant une pull request, vous acceptez que votre contenu soit publié sous licence [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.fr).

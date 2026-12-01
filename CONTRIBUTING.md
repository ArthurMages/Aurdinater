# Contribuer à Aurdinater

Merci de vouloir partager votre expérience ! Ce guide résume ce qu'il faut savoir avant d'ouvrir une pull request. Le fonctionnement global est décrit dans la section *Processus de contribution* du [README](README.md).

## Avant de commencer

- Vérifiez qu'un contenu similaire n'existe pas déjà (recherche sur le site ou dans `content/`).
- Un contenu = une pull request, depuis une branche `contrib/<slug>`.
- Vous ne savez pas utiliser Git ? Utilisez le formulaire [« Proposer un article »](../../issues/new?template=proposer-article.yml).

## Format attendu

| Élément | Règle |
|---|---|
| Emplacement | `content/articles/AAAA-MM-JJ-<slug>.md` ou `content/fiches/<slug>.md` |
| Slug | minuscules, chiffres et tirets uniquement (`kebab-case`) |
| Front matter | `title`, `type`, `author`, `date`, `category`, `summary` obligatoires ; `tags` facultatif (5 max) |
| Catégories | `linux`, `cloud`, `kubernetes`, `reseau`, `securite`, `observabilite`, `automatisation` |
| Longueur | article : 300 à 5 000 mots · fiche : 80 à 1 200 mots |
| Auteur | fichier `content/auteurs/<login-github>.yml` (`name`, `github`, `bio`) |
| Images | `content/images/`, formats PNG/JPG/SVG/WebP, 500 Ko max |

## Ce qui est refusé

- Contenu promotionnel ou publicitaire déguisé ;
- Copie d'un contenu existant sans autorisation ;
- Données sensibles : secrets, clés, mots de passe, adresses IP internes, noms de clients ;
- Propos discriminants ou irrespectueux.

## Vérifier localement

```bash
pip install -r requirements.txt
python scripts/validate.py      # vérifie vos contenus comme le fera la CI
python scripts/build.py         # génère le site dans public/
python -m http.server -d public # aperçu sur http://localhost:8000
```

## Messages de commit

Format conseillé : `<type>: <description>` avec `content`, `fix`, `docs`, `feat`, `ci`, `test` ou `chore`.
Exemple : `content: ajoute la fiche « Disque plein sur un nœud Kubernetes »`.

## Licence

En ouvrant une pull request, vous acceptez que votre contenu soit publié sous licence [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.fr).

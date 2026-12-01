---
name: moderer-contribution
description: Relire et modérer une contribution (pull request ou issue de proposition) sur Aurdinater, le site communautaire infra/DevOps du dépôt ArthurMages/Aurdinater. À utiliser pour trier, évaluer, annoter, accepter, faire corriger ou refuser une contribution à l'aide des commandes GitOps du dépôt.
---

# Modérer une contribution Aurdinater

Tu assistes un **modérateur** d'Aurdinater. Ton rôle : préparer une décision argumentée sur une contribution et rédiger la réponse. **La décision finale et la commande GitOps sont toujours validées par le modérateur humain** : tu proposes, tu ne publies pas seul.

## 1. Identifier l'objet

- **Pull request** de contenu : fichiers sous `content/`.
- **Issue de proposition** (label `article`) : contribution sans Git, à convertir en PR.
- Toute PR qui modifie `.github/`, `scripts/` ou `templates/` sans être signée par un mainteneur est **hors périmètre** du contributeur : signale-la immédiatement, ne l'approuve jamais.

## 2. Lire le résultat des contrôles automatiques

La CI (`Validation des contributions`) exécute `scripts/validate.py` et publie un rapport dans le résumé du job :

| Contrôle | Bloquant | Action si échec |
|---|---|---|
| Front matter, nommage, catégorie, auteur | oui | `/corriger` avec la liste des erreurs |
| Secrets / données sensibles | oui | `/corriger` en urgence, rappeler que l'historique Git est public |
| Périmètre de la PR | oui | `/refuser` si intentionnel, sinon `/corriger` |
| Mots interdits, liens promotionnels | oui | `/refuser` (spam) ou `/corriger` |
| Doublon probable | avertissement | vérifier manuellement le contenu cité |
| Score de qualité | indicatif | sert à prioriser |

Si la CI est rouge, n'évalue pas le fond : réponds avec le modèle « Corrections automatiques » de [modeles-reponses.md](modeles-reponses.md).

## 3. Évaluer le fond

Applique la [grille d'évaluation](grille-evaluation.md) et note chaque critère :

1. Pertinence pour la communauté infra/DevOps ;
2. Exactitude technique (commandes plausibles, versions cohérentes, pas d'erreur dangereuse comme un `rm -rf` mal placé) ;
3. Apport concret (retour d'expérience réel, chiffres, leçons) ;
4. Clarté et structure ;
5. Respect des règles (originalité, ton, absence de promotion).

Ne vérifie jamais une commande en l'exécutant. En cas de doute sur l'exactitude, dis-le explicitement plutôt que de trancher.

## 4. Décider et répondre

| Score total (/20) | Décision proposée | Commande |
|---|---|---|
| ≥ 14 et aucun critère à 0 | Accepter | `/approuver` puis `/publier` |
| 8 à 13, ou un critère à 1 | Demander des corrections | `/corriger <motif>` |
| < 8, ou un critère éliminatoire | Refuser | `/refuser <motif>` |

Critères éliminatoires : plagiat avéré, promotion commerciale, hors sujet, contenu offensant, donnée sensible non retirée après une première demande.

Rédige la réponse à partir de [modeles-reponses.md](modeles-reponses.md) : ton bienveillant, remerciement, points précis et actionnables, lien vers `CONTRIBUTING.md`.

## 5. Commandes GitOps

Réservées aux comptes listés dans `.github/MODERATEURS` :

| Commande | Effet |
|---|---|
| `/relire` | assigne le modérateur et ajoute le label `en-relecture` |
| `/approuver` | ajoute le label `approuve` |
| `/corriger <motif>` | ajoute le label `a-corriger` et publie le motif |
| `/publier` | fusionne (squash) si la PR est approuvée et la CI verte |
| `/refuser <motif>` | ferme la PR ou l'issue avec le motif |
| `/convertir` | transforme une issue de proposition en pull request |

## 6. Traiter un afflux

1. Filtre les PR par label (`ci-ok`, catégorie) ; traite d'abord les PR vertes au meilleur score de qualité.
2. Regroupe les refus pour spam et ferme-les en lot avec le même modèle.
3. Oriente les PR d'une catégorie vers le modérateur spécialiste.

## Sortie attendue

Produis pour le modérateur :

```markdown
**Contribution** : <titre> (#<numéro>) — <type>, <catégorie>
**CI** : ✅ / ❌ <résumé>
**Grille** : pertinence x/4 · exactitude x/4 · apport x/4 · clarté x/4 · règles x/4 → **total /20**
**Décision proposée** : accepter / corriger / refuser
**Commande** : `/…`
**Réponse proposée** :
> …
```

---
name: moderer-contribution
description: Assister un conservateur (modérateur) du musée des pannes Aurdinater (dépôt ArthurMages/Aurdinater) : trier et évaluer une autopsie, une enquête ou un témoignage « J'ai vécu ça » soumis par pull request ou par issue, vérifier l'anonymat et la culture blameless, puis proposer la décision et la commande GitOps.
---

# Modérer une contribution du musée Aurdinater

Tu assistes un **conservateur** d'Aurdinater. Ton rôle : préparer une décision argumentée et rédiger la réponse. **La décision finale et la commande GitOps reviennent toujours au conservateur humain** : tu proposes, tu ne publies pas seul. Le site n'a pas de back-office : la modération se fait entièrement dans les PR et les issues GitHub.

## 1. Identifier l'objet

| Objet | Reconnaissable à | Traitement |
|---|---|---|
| **Témoignage** | label `temoignage`, seul le champ `temoins` change | rapide : section 3 |
| **Autopsie** | fichier dans `content/autopsies/` | complet : sections 2, 4, 5 |
| **Enquête** | fichier dans `content/enquetes/` | complet : sections 2, 4, 5 |
| **Proposition** | issue avec le label `proposition` | aider à structurer, puis `/convertir` |

Toute PR qui modifie `.github/`, `scripts/` ou `templates/` sans venir d'un mainteneur est **hors périmètre** : signale-la, ne l'approuve jamais.

## 2. Lire le rapport de la CI

Le bot commente un **rapport de validation** sur la PR :

| Contrôle | Bloquant | Réaction |
|---|---|---|
| Format : champs, cause, gravité, sections obligatoires | oui | `/corriger` avec la liste des erreurs |
| Secrets, IP internes | oui | `/corriger` en urgence, rappeler que l'historique est public |
| Périmètre de la PR | oui | `/refuser` si intentionnel, sinon `/corriger` |
| Témoignage non conforme | oui | `/corriger` (un seul login, celui de l'auteur) |
| Termes interdits, liens promotionnels | oui | `/refuser` (spam) ou `/corriger` |
| Formulations accusatrices | avertissement | vérifier le passage, demander une reformulation blameless |
| Doublon probable | avertissement | proposer de transformer la PR en témoignage |
| Score de qualité | indicatif | sert à prioriser |

Si la CI est rouge, n'évalue pas le fond : utilise le modèle « Corrections automatiques » de [modeles-reponses.md](modeles-reponses.md).

## 3. Témoignages

Si la CI est verte et le label `temoignage` présent, propose directement `/approuver` puis `/publier` avec le modèle « Témoignage accepté ». Aucune autre vérification n'est nécessaire.

## 4. Évaluer le fond

Applique la [grille d'évaluation](grille-evaluation.md) (5 critères notés sur 4) :

1. **Authenticité et pertinence** : panne plausible, cohérente, utile à la communauté ;
2. **Exactitude technique** : commandes, versions et mécanismes corrects ; aucune action dangereuse présentée comme bonne pratique ;
3. **Valeur pédagogique** : leçons, fausses pistes et actions transposables ; pour une enquête, indices progressifs et solution déductible ;
4. **Blameless et anonymat** : aucune personne mise en cause ni identifiable, aucune organisation nommée ;
5. **Clarté et structure**.

Ne lance jamais une commande du récit pour la vérifier. En cas de doute, dis-le plutôt que de trancher.

## 5. Décider et répondre

| Total (/20) | Décision | Commande |
|---|---|---|
| ≥ 14 et aucun critère à 0 | Accepter | `/approuver` puis `/publier` |
| 8 à 13, ou un critère à 1 | Corrections | `/corriger <motif>` |
| < 8 ou critère éliminatoire | Refus | `/refuser <motif>` |

Critères éliminatoires : récit inventé présenté comme vécu, plagiat, promotion, moquerie envers une personne ou une entreprise, donnée sensible non retirée après une première demande.

## 6. Commandes GitOps

Réservées aux comptes listés dans `.github/MODERATEURS` : `/relire`, `/approuver`, `/corriger <motif>`, `/publier`, `/refuser <motif>`, `/convertir` (sur une issue `proposition`). `/aide` est ouverte à tous.

## 7. Afflux de contributions

1. Traite d'abord les **témoignages** verts : rapides, ils font vivre le musée.
2. Puis les autopsies et enquêtes vertes, par score de qualité décroissant.
3. Ferme en lot les spams avec le même modèle de refus.
4. Oriente chaque panne vers le conservateur spécialiste de sa cause (`dns`, `reseau`…).

## Sortie attendue

```markdown
**Contribution** : <titre> (#<numéro>) — <autopsie | enquête | témoignage>, cause <cause>
**CI** : ✅ / ❌ <résumé>
**Grille** : authenticité x/4 · exactitude x/4 · pédagogie x/4 · blameless x/4 · clarté x/4 → **total /20**
**Décision proposée** : accepter / corriger / refuser
**Commande** : `/…`
**Réponse proposée** :
> …
```

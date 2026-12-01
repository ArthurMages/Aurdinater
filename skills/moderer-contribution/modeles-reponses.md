# Modèles de réponse des conservateurs

Remplacer les éléments entre `<>`. Toujours remercier, rester factuel et proposer une suite.

## Prise en charge

```markdown
/relire

Bonjour @<auteur>, merci d'exposer cette panne au musée ! Je m'occupe de la relecture et reviens vers vous rapidement.
```

## Témoignage accepté

```markdown
/approuver

Merci @<auteur> ! Vous rejoignez les témoins de « <titre> ». Courage, vous n'étiez pas seul·e cette nuit-là.

/publier
```

## Corrections automatiques (CI en échec)

```markdown
Bonjour @<auteur>, merci pour votre contribution !

La validation automatique a relevé quelques points à corriger avant la relecture :

<liste des erreurs du rapport>

Le format attendu est décrit dans [CONTRIBUTING.md](../blob/main/CONTRIBUTING.md). Poussez vos corrections sur la même branche : la validation se relancera seule.
```

## Reformulation blameless

```markdown
/corriger reformulation blameless nécessaire

Bonjour @<auteur>, ce récit est passionnant, merci ! Quelques passages désignent une personne plutôt qu'un mécanisme :

- « <citation> » → par exemple : « <proposition centrée sur le système> »

Le musée raconte des systèmes qui tombent, pas des personnes qui échouent : c'est ce qui permet à chacun d'oser raconter ses pannes.
```

## Donnée sensible détectée

```markdown
/corriger donnée sensible détectée

Bonjour @<auteur>, la validation a détecté ce qui ressemble à <un secret / une adresse IP interne / un nom d'hôte réel> (<fichier>, ligne <n>).

⚠️ L'historique Git d'une pull request est public. Si ce secret est réel, **révoquez-le immédiatement**, même après correction.

Remplacez-le par une valeur fictive (`192.0.2.10`, `srv-app-01.example.org`, `<SECRET>`) puis poussez la correction.
```

## Demande de compléments

```markdown
/corriger quelques compléments avant exposition

Merci @<auteur> ! Pour que les visiteurs en tirent le maximum, pourriez-vous :

1. <préciser la chronologie entre HH:MM et HH:MM>
2. <détailler ce qui a permis de trouver la cause>
```

## Doublon : proposer un témoignage

```markdown
/refuser cette panne est déjà exposée : <lien>

Bonjour @<auteur>, merci ! Une autopsie très proche existe déjà : <lien>. Vous pouvez y ajouter votre nom avec le bouton « 🙋 J'ai vécu ça », ou la compléter par une PR si votre expérience apporte un éclairage différent.
```

## Refus : hors sujet ou promotion

```markdown
/refuser <hors sujet | contenu promotionnel>

Merci @<auteur> pour le temps consacré à cette proposition. Elle ne correspond pas aux règles du musée (voir [CONTRIBUTING.md](../blob/main/CONTRIBUTING.md)) et ne peut pas être exposée.
```

## Conversion d'une proposition

```markdown
/convertir

Merci @<auteur> ! Votre récit est prêt : je le convertis en pull request. Le commit sera à votre nom et vous pourrez suivre la publication dans la PR liée.
```

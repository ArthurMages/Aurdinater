# Modèles de réponse de modération

Remplacer les éléments entre `<>`. Toujours remercier, rester factuel et proposer une suite.

## Prise en charge

```markdown
/relire

Bonjour @<auteur>, merci pour cette contribution ! Je m'occupe de sa relecture et reviens vers vous rapidement.
```

## Corrections automatiques (CI en échec)

```markdown
Bonjour @<auteur>, merci pour votre proposition !

La validation automatique a relevé quelques points à corriger avant la relecture :

<liste des erreurs du rapport de validation>

Le détail du format attendu est dans [CONTRIBUTING.md](../blob/main/CONTRIBUTING.md). Poussez simplement vos corrections sur la même branche : la validation se relancera automatiquement.
```

## Demande de corrections sur le fond

```markdown
/corriger quelques précisions sont nécessaires avant publication

Bonjour @<auteur>, merci pour ce retour d'expérience très intéressant !

Avant publication, pourriez-vous :

1. <point précis et actionnable>
2. <point précis et actionnable>

N'hésitez pas à répondre ici si une demande ne vous semble pas pertinente.
```

## Donnée sensible détectée

```markdown
/corriger donnée sensible détectée

Bonjour @<auteur>, la validation a détecté ce qui ressemble à <un secret / une adresse IP interne / un nom de client> (<fichier>, ligne <n>).

⚠️ L'historique Git d'une pull request est public. Si ce secret est réel, **révoquez-le immédiatement**, même après correction du fichier.

Remplacez-le par une valeur fictive (par exemple `192.0.2.10` ou `<VOTRE_TOKEN>`) puis poussez la correction.
```

## Acceptation

```markdown
/approuver

Merci @<auteur> pour cette excellente contribution ! Elle est validée et sera en ligne dans quelques minutes après fusion.

/publier
```

## Refus – hors sujet

```markdown
/refuser contenu hors de la thématique du site

Bonjour @<auteur>, merci pour le temps consacré à cette proposition. Aurdinater est consacré à l'infrastructure, au DevOps et au SRE, et ce sujet sort de ce périmètre. Nous ne pouvons donc pas le publier, mais il trouverait sans doute sa place sur <piste éventuelle>.
```

## Refus – promotion ou spam

```markdown
/refuser contenu promotionnel

Cette contribution présente un caractère promotionnel contraire aux règles du site (voir [CONTRIBUTING.md](../blob/main/CONTRIBUTING.md)). Elle est fermée.
```

## Refus – doublon

```markdown
/refuser doublon de <lien vers le contenu existant>

Bonjour @<auteur>, merci ! Un contenu très proche existe déjà : <lien>. Si votre expérience apporte un éclairage différent, nous serions ravis que vous complétiez ce contenu existant par une nouvelle pull request.
```

## Conversion d'une issue en pull request

```markdown
/convertir

Merci @<auteur> ! Votre proposition est prête : je la convertis en pull request. Vous serez crédité comme auteur et pourrez suivre la publication dans la PR liée.
```

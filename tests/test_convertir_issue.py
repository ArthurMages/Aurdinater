import datetime as dt

import pytest
import yaml

import convertir_issue as conv

CORPS = """### Type

autopsie

### Titre

Le TTL de 86 400 secondes : journée blanche

### Cause racine

dns

### Gravité (autopsie) ou difficulté (enquête)

2

### Durée d'indisponibilité en minutes (autopsie uniquement)

52

### Tags (séparés par des virgules, 5 maximum)

DNS, migration, TTL

### Résumé

Une migration sans abaisser le TTL.

### Récit (Markdown)

```markdown
## Chronologie

- **09:00** – bascule.

```bash
dig example.org
```
```

### Engagements

- [X] Le récit est blameless et ne cite aucune personne, aucun client ni aucune entreprise.
"""


def meta(texte: str) -> dict:
    return yaml.safe_load(texte.split("---")[1])


def test_analyse_du_formulaire():
    v = conv.analyser_formulaire(CORPS)
    assert v["type"] == "autopsie" and v["cause"] == "dns" and v["niveau"] == "2" and v["duree"] == "52"
    assert "engagements" not in v


def test_reponse_vide():
    v = conv.analyser_formulaire("### Tags (séparés par des virgules, 5 maximum)\n\n_No response_\n")
    assert v["tags"] == ""


def test_slugifier():
    assert conv.slugifier("Le TTL : 86 400 secondes !") == "le-ttl-86-400-secondes"
    assert conv.slugifier("???") == "proposition"


def test_autopsie_generee():
    fichiers = conv.construire_fichiers(conv.analyser_formulaire(CORPS), "nouvel-auteur", dt.date(2026, 12, 3))
    chemin = "content/autopsies/2026-12-03-le-ttl-de-86-400-secondes-journee-blanche.md"
    assert set(fichiers) == {chemin, "content/auteurs/nouvel-auteur.yml"}
    m = meta(fichiers[chemin])
    assert (m["severite"], m["duree"], m["temoins"]) == (2, 52, [])
    assert m["tags"] == ["dns", "migration", "ttl"] and m["author"] == "nouvel-auteur"
    # Le bloc ```markdown est retiré, les blocs de code internes sont conservés
    assert "```markdown" not in fichiers[chemin] and "```bash" in fichiers[chemin]


def test_enquete_generee_sans_date_dans_le_nom():
    v = conv.analyser_formulaire(CORPS) | {"type": "enquete", "niveau": "3"}
    fichiers = conv.construire_fichiers(v, "ArthurMages", dt.date(2026, 12, 3))
    chemin = next(iter(fichiers))
    assert chemin == "content/enquetes/le-ttl-de-86-400-secondes-journee-blanche.md"
    m = meta(fichiers[chemin])
    assert m["difficulte"] == 3 and "severite" not in m and "temoins" not in m


def test_titre_avec_guillemets_reste_du_yaml_valide():
    v = conv.analyser_formulaire(CORPS) | {"titre": 'Le "vrai" problème: DNS'}
    fichiers = conv.construire_fichiers(v, "ArthurMages", dt.date(2026, 12, 3))
    assert meta(next(iter(fichiers.values())))["title"] == 'Le "vrai" problème: DNS'


def test_duree_non_numerique():
    v = conv.analyser_formulaire(CORPS) | {"duree": "une heure"}
    with pytest.raises(conv.PropositionInvalide):
        conv.construire_fichiers(v, "a", dt.date.today())


def test_proposition_incomplete():
    with pytest.raises(conv.PropositionInvalide):
        conv.construire_fichiers({"titre": "x"}, "a", dt.date.today())

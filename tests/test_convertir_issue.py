import datetime as dt

import pytest
import yaml

import convertir_issue as conv

CORPS = """### Titre

Redémarrer proprement un cluster etcd

### Type de contenu

fiche

### Catégorie

kubernetes

### Tags (séparés par des virgules, 5 maximum)

etcd, Kubernetes, incident

### Résumé

Les étapes pour redémarrer etcd sans perdre le quorum.

### Contenu (Markdown)

```markdown
## Symptôme

Le quorum est perdu.
```

### Engagements

- [X] Ce contenu est original et ne contient aucune donnée sensible.
"""


def test_analyse_du_formulaire():
    v = conv.analyser_formulaire(CORPS)
    assert v["titre"] == "Redémarrer proprement un cluster etcd"
    assert v["type"] == "fiche" and v["categorie"] == "kubernetes"
    assert "engagements" not in v


def test_reponse_vide():
    v = conv.analyser_formulaire("### Tags (séparés par des virgules, 5 maximum)\n\n_No response_\n")
    assert v["tags"] == ""


def test_slugifier():
    assert conv.slugifier("Redémarrer proprement : etcd !") == "redemarrer-proprement-etcd"
    assert conv.slugifier("???") == "proposition"


def test_fichiers_generes():
    fichiers = conv.construire_fichiers(conv.analyser_formulaire(CORPS), "nouvel-auteur", dt.date(2026, 12, 3))
    chemin = "content/fiches/redemarrer-proprement-un-cluster-etcd.md"
    assert set(fichiers) == {chemin, "content/auteurs/nouvel-auteur.yml"}

    texte = fichiers[chemin]
    meta = yaml.safe_load(texte.split("---")[1])
    assert meta["title"] == "Redémarrer proprement un cluster etcd"
    assert meta["tags"] == ["etcd", "kubernetes", "incident"]
    assert meta["author"] == "nouvel-auteur"
    assert "```markdown" not in texte and "## Symptôme" in texte


def test_article_prefixe_par_la_date():
    v = conv.analyser_formulaire(CORPS) | {"type": "article"}
    fichiers = conv.construire_fichiers(v, "ArthurMages", dt.date(2026, 12, 3))
    assert list(fichiers) == ["content/articles/2026-12-03-redemarrer-proprement-un-cluster-etcd.md"]


def test_titre_avec_guillemets_reste_du_yaml_valide():
    v = conv.analyser_formulaire(CORPS) | {"titre": 'Le "vrai" problème: DNS'}
    fichiers = conv.construire_fichiers(v, "ArthurMages", dt.date(2026, 12, 3))
    texte = next(iter(fichiers.values()))
    assert yaml.safe_load(texte.split("---")[1])["title"] == 'Le "vrai" problème: DNS'


def test_proposition_incomplete():
    with pytest.raises(conv.PropositionInvalide):
        conv.construire_fichiers({"titre": "x"}, "a", dt.date.today())

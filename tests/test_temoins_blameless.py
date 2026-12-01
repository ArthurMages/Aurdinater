from pathlib import Path

import controle_blameless as bl
import controle_temoins as tm
from rapport import ERREUR

EXPRESSIONS = bl.charger_expressions(Path(__file__).resolve().parent.parent / "scripts" / "expressions_accusatrices.txt")

AVANT = """---
title: "Panne"
type: autopsie
cause: dns
temoins: [alice]
---

## Chronologie
Récit.
"""


def test_temoignage_valide():
    apres = AVANT.replace("temoins: [alice]", "temoins: [alice, bob]")
    pbs, pur = tm.comparer(AVANT, apres, "a.md", "bob")
    assert pbs == [] and pur


def test_temoignage_au_nom_d_un_autre():
    apres = AVANT.replace("temoins: [alice]", "temoins: [alice, carol]")
    pbs, _ = tm.comparer(AVANT, apres, "a.md", "bob")
    assert [p.niveau for p in pbs] == [ERREUR] and "votre propre identifiant" in pbs[0].message


def test_plusieurs_temoins_ajoutes():
    apres = AVANT.replace("temoins: [alice]", "temoins: [alice, bob, carol]")
    pbs, _ = tm.comparer(AVANT, apres, "a.md", "bob")
    assert any("un seul identifiant" in p.message for p in pbs)


def test_temoin_retire():
    apres = AVANT.replace("temoins: [alice]", "temoins: []")
    pbs, _ = tm.comparer(AVANT, apres, "a.md", "bob")
    assert any("retiré" in p.message for p in pbs)


def test_temoignage_avec_autre_modification_n_est_pas_pur():
    apres = AVANT.replace("temoins: [alice]", "temoins: [alice, bob]").replace("Récit.", "Récit modifié.")
    pbs, pur = tm.comparer(AVANT, apres, "a.md", "bob")
    assert pbs == [] and not pur


def test_pas_de_changement_de_temoins():
    pbs, pur = tm.comparer(AVANT, AVANT.replace("Récit.", "Autre récit."), "a.md", "bob")
    assert pbs == [] and not pur


def test_formulation_accusatrice():
    pbs = bl.controler_texte("Ce jour-là, c'est la faute de l'équipe réseau.", "a.md", EXPRESSIONS)
    assert len(pbs) == 1 and "accusatrice" in pbs[0].message


def test_mention_de_personne():
    pbs = bl.controler_texte("Puis @jdupont a relancé le service.", "a.md", EXPRESSIONS)
    assert len(pbs) == 1 and "@jdupont" in pbs[0].message


def test_email_et_blocs_de_code_ignores():
    texte = "Écrire à admin@example.org.\n\n```text\nuser@host:~$ le stagiaire a lancé rm\n```\n"
    assert bl.controler_texte(texte, "a.md", EXPRESSIONS) == []


def test_recit_blameless():
    texte = "Un script de maintenance a été lancé sur le mauvais environnement."
    assert bl.controler_texte(texte, "a.md", EXPRESSIONS) == []

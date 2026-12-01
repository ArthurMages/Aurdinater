import shutil

import controle_qualite as q
from contenus import RACINE, charger_config, lire_contenu
from rapport import AVERTISSEMENT, ERREUR

CONFIG = charger_config(RACINE)


def controler(contenu_dir, *fichiers):
    return q.controler(list(fichiers), contenu_dir, contenu_dir.parent, CONFIG)


def test_jaccard():
    a, b = q.ngrammes("un deux trois quatre cinq six"), q.ngrammes("un deux trois quatre cinq sept")
    assert q.jaccard(a, a) == 1.0
    assert 0 < q.jaccard(a, b) < 1
    assert q.jaccard(set(), a) == 0.0


def test_pas_de_doublon(contenu_dir):
    assert controler(contenu_dir, *contenu_dir.glob("*/*.md")) == []


def test_slug_deja_utilise(contenu_dir):
    copie = contenu_dir / "enquetes" / "autopsie-de-test.md"
    shutil.copy(contenu_dir / "enquetes" / "enquete-de-test.md", copie)
    erreurs = [p for p in controler(contenu_dir, copie) if p.niveau == ERREUR]
    assert len(erreurs) == 1 and "déjà utilisé" in erreurs[0].message


def test_copie_quasi_identique(contenu_dir):
    source = contenu_dir / "autopsies" / "2026-12-01-autopsie-de-test.md"
    copie = contenu_dir / "autopsies" / "2026-12-02-autre-autopsie.md"
    copie.write_text(source.read_text(encoding="utf-8").replace("2026-12-01", "2026-12-02"), encoding="utf-8")
    pbs = controler(contenu_dir, copie)
    assert {p.niveau for p in pbs} == {AVERTISSEMENT}
    assert any("titre" in p.message for p in pbs) and any("texte similaire" in p.message for p in pbs)


def test_score_qualite_bornes():
    for f in (RACINE / "content").glob("*/*.md"):
        assert 0 <= q.score_qualite(lire_contenu(f)) <= 100


def test_score_recompense_la_structure(contenu_dir):
    e = lire_contenu(contenu_dir / "enquetes" / "enquete-de-test.md")
    e.corps = "## Le dossier\n\nTexte court.\n"
    base = q.score_qualite(e)
    e.corps += "\n## Indice 1\n\n```bash\ndig\n```\n\n## Indice 2\n\n- étape\n\n[doc](https://example.org)\n\n## Solution\n\nX\n"
    assert q.score_qualite(e) > base


def test_scores_par_fichier(contenu_dir):
    scores = q.scores(list(contenu_dir.glob("*/*.md")), contenu_dir, contenu_dir.parent)
    assert set(scores) == {"content/autopsies/2026-12-01-autopsie-de-test.md", "content/enquetes/enquete-de-test.md"}

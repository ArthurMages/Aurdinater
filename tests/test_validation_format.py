from pathlib import Path

import controle_format
from contenus import RACINE, charger_config
from rapport import ERREUR

CONFIG = charger_config(RACINE)


def problemes(contenu_dir: Path, *fichiers: Path):
    return controle_format.controler(list(fichiers), contenu_dir, contenu_dir.parent, CONFIG)


def ecrire(chemin: Path, texte: str) -> Path:
    chemin.write_text(texte, encoding="utf-8")
    return chemin


def autopsie(contenu_dir: Path) -> Path:
    return contenu_dir / "autopsies" / "2026-12-01-autopsie-de-test.md"


def enquete(contenu_dir: Path) -> Path:
    return contenu_dir / "enquetes" / "enquete-de-test.md"


def remplacer(chemin: Path, ancien: str, nouveau: str) -> Path:
    texte = chemin.read_text(encoding="utf-8")
    assert ancien in texte, ancien
    return ecrire(chemin, texte.replace(ancien, nouveau))


def messages(pbs):
    return " | ".join(p.message for p in pbs)


def test_contenus_valides(contenu_dir):
    assert problemes(contenu_dir, *sorted(contenu_dir.rglob("*.*"))) == []


def test_contenus_du_depot_valides():
    contenu_dir = RACINE / "content"
    fichiers = [f for f in contenu_dir.rglob("*") if f.is_file() and f.name != ".gitkeep"]
    erreurs = [p for p in controle_format.controler(fichiers, contenu_dir, RACINE, CONFIG) if p.niveau == ERREUR]
    assert erreurs == []


def test_front_matter_absent(contenu_dir):
    f = ecrire(contenu_dir / "enquetes" / "sans-entete.md", "# Titre\n")
    assert "front matter" in messages(problemes(contenu_dir, f))


def test_champ_specifique_manquant(contenu_dir):
    f = remplacer(autopsie(contenu_dir), "duree: 90\n", "")
    assert "duree" in messages(problemes(contenu_dir, f))


def test_cause_inconnue(contenu_dir):
    f = remplacer(autopsie(contenu_dir), "cause: dns", "cause: malchance")
    assert "cause « malchance » inconnue" in messages(problemes(contenu_dir, f))


def test_severite_hors_bornes(contenu_dir):
    f = remplacer(autopsie(contenu_dir), "severite: 2", "severite: 7")
    assert "severite doit être un entier entre 1 et 4" in messages(problemes(contenu_dir, f))


def test_difficulte_hors_bornes(contenu_dir):
    f = remplacer(enquete(contenu_dir), "difficulte: 2", "difficulte: 4")
    assert "difficulte" in messages(problemes(contenu_dir, f))


def test_auteur_sans_fiche(contenu_dir):
    f = remplacer(autopsie(contenu_dir), "author: testeur", "author: inconnu")
    assert "auteur « inconnu »" in messages(problemes(contenu_dir, f))


def test_type_incoherent_avec_dossier(contenu_dir):
    f = remplacer(autopsie(contenu_dir), "type: autopsie", "type: enquete")
    assert "incohérent" in messages(problemes(contenu_dir, f))


def test_nom_autopsie_sans_date(contenu_dir):
    f = autopsie(contenu_dir).rename(contenu_dir / "autopsies" / "autopsie-sans-date.md")
    assert "AAAA-MM-JJ" in messages(problemes(contenu_dir, f))


def test_slug_invalide_ou_reserve(contenu_dir):
    f = enquete(contenu_dir).rename(contenu_dir / "enquetes" / "Mon_Enquete.md")
    assert "slug" in messages(problemes(contenu_dir, f))
    g = f.rename(contenu_dir / "enquetes" / "index.md")
    assert "réservé" in messages(problemes(contenu_dir, g))


def test_date_du_nom_differente(contenu_dir):
    f = remplacer(autopsie(contenu_dir), "date: 2026-12-01", "date: 2026-11-30")
    assert "diffère" in messages(problemes(contenu_dir, f))


def test_section_obligatoire_d_autopsie(contenu_dir):
    f = remplacer(autopsie(contenu_dir), "## Cause racine", "## Explications")
    assert "Cause racine" in messages(problemes(contenu_dir, f))


def test_enquete_sans_solution(contenu_dir):
    f = remplacer(enquete(contenu_dir), "## Solution", "## Conclusion")
    assert "Solution" in messages(problemes(contenu_dir, f))


def test_enquete_sans_indice(contenu_dir):
    f = remplacer(enquete(contenu_dir), "## Indice 1", "## Piste 1")
    f = remplacer(f, "## Indice 2", "## Piste 2")
    assert "Indice" in messages(problemes(contenu_dir, f))


def test_solution_pas_en_dernier(contenu_dir):
    f = ecrire(enquete(contenu_dir), enquete(contenu_dir).read_text(encoding="utf-8") + "\n## Indice 3 – Trop tard\n\nX\n")
    assert "dernière" in messages(problemes(contenu_dir, f))


def test_source_inexistante(contenu_dir):
    f = remplacer(enquete(contenu_dir), "source: 2026-12-01-autopsie-de-test", "source: 2020-01-01-fantome")
    assert "aucune autopsie" in messages(problemes(contenu_dir, f))


def test_temoins_invalides(contenu_dir):
    f = remplacer(autopsie(contenu_dir), "temoins: [temoin-un]", "temoins: [temoin-un, temoin-un, 'pas un login !']")
    m = messages(problemes(contenu_dir, f))
    assert "plusieurs fois" in m and "invalide" in m


def test_trop_de_tags(contenu_dir):
    f = remplacer(autopsie(contenu_dir), "tags: [test, dns]", "tags: [a, b, c, d, e, f]")
    assert "maximum 5" in messages(problemes(contenu_dir, f))


def test_contenu_trop_court(contenu_dir):
    f = remplacer(autopsie(contenu_dir), "Texte de démonstration " * 140, "Court.")
    assert "mots" in messages(problemes(contenu_dir, f))


def test_fiche_auteur_incoherente(contenu_dir):
    f = ecrire(contenu_dir / "auteurs" / "autre.yml", "name: Autre A.\ngithub: pas-pareil\nbio: Test.\n")
    assert "nom du fichier" in messages(problemes(contenu_dir, f))


def test_emplacement_non_prevu(contenu_dir):
    f = ecrire(contenu_dir / "brouillon.md", "texte")
    assert "emplacement non prévu" in messages(problemes(contenu_dir, f))

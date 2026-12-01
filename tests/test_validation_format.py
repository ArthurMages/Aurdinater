from pathlib import Path

import controle_format
from contenus import RACINE, charger_config
from rapport import ERREUR

CONFIG = charger_config(RACINE)


def problemes(contenu_dir: Path, *fichiers: Path):
    racine = contenu_dir.parent
    return controle_format.controler(list(fichiers), contenu_dir, racine, CONFIG)


def ecrire(chemin: Path, texte: str) -> Path:
    chemin.write_text(texte, encoding="utf-8")
    return chemin


def article(contenu_dir: Path) -> Path:
    return contenu_dir / "articles" / "2026-12-01-article-de-test.md"


def remplacer(chemin: Path, ancien: str, nouveau: str) -> Path:
    return ecrire(chemin, chemin.read_text(encoding="utf-8").replace(ancien, nouveau))


def messages(pbs):
    return " | ".join(p.message for p in pbs)


def test_contenus_valides(contenu_dir):
    fichiers = sorted(contenu_dir.rglob("*.*"))
    assert problemes(contenu_dir, *fichiers) == []


def test_contenus_du_depot_valides():
    contenu_dir = RACINE / "content"
    fichiers = [f for f in contenu_dir.rglob("*") if f.is_file() and f.name != ".gitkeep"]
    erreurs = [p for p in controle_format.controler(fichiers, contenu_dir, RACINE, CONFIG) if p.niveau == ERREUR]
    assert erreurs == []


def test_front_matter_absent(contenu_dir):
    f = ecrire(contenu_dir / "fiches" / "sans-entete.md", "# Titre\n")
    assert "front matter" in messages(problemes(contenu_dir, f))


def test_champ_manquant(contenu_dir):
    f = remplacer(article(contenu_dir), 'summary: "Résumé de l\'article de test."\n', "")
    assert "summary" in messages(problemes(contenu_dir, f))


def test_categorie_inconnue(contenu_dir):
    f = remplacer(article(contenu_dir), "category: linux", "category: cuisine")
    assert "catégorie « cuisine » inconnue" in messages(problemes(contenu_dir, f))


def test_auteur_sans_fiche(contenu_dir):
    f = remplacer(article(contenu_dir), "author: testeur", "author: inconnu")
    assert "auteur « inconnu »" in messages(problemes(contenu_dir, f))


def test_type_incoherent_avec_dossier(contenu_dir):
    f = remplacer(article(contenu_dir), "type: article", "type: fiche")
    assert "incohérent" in messages(problemes(contenu_dir, f))


def test_nom_article_sans_date(contenu_dir):
    f = article(contenu_dir).rename(contenu_dir / "articles" / "article-sans-date.md")
    assert "AAAA-MM-JJ" in messages(problemes(contenu_dir, f))


def test_slug_invalide(contenu_dir):
    f = (contenu_dir / "fiches" / "fiche-de-test.md").rename(contenu_dir / "fiches" / "Ma_Fiche.md")
    assert "slug" in messages(problemes(contenu_dir, f))


def test_date_du_nom_differente(contenu_dir):
    f = remplacer(article(contenu_dir), "date: 2026-12-01", "date: 2026-11-30")
    assert "diffère" in messages(problemes(contenu_dir, f))


def test_trop_de_tags(contenu_dir):
    f = remplacer(article(contenu_dir), "tags: [test, linux]", "tags: [a, b, c, d, e, f]")
    assert "maximum 5" in messages(problemes(contenu_dir, f))


def test_contenu_trop_court(contenu_dir):
    f = ecrire(contenu_dir / "fiches" / "fiche-de-test.md",
               (contenu_dir / "fiches" / "fiche-de-test.md").read_text(encoding="utf-8").split("## Symptôme")[0] + "Trop court.")
    assert "mots" in messages(problemes(contenu_dir, f))


def test_fiche_auteur_incoherente(contenu_dir):
    f = ecrire(contenu_dir / "auteurs" / "autre.yml", "name: Autre A.\ngithub: pas-pareil\nbio: Test.\n")
    assert "nom du fichier" in messages(problemes(contenu_dir, f))


def test_emplacement_non_prevu(contenu_dir):
    f = ecrire(contenu_dir / "brouillon.md", "texte")
    assert "emplacement non prévu" in messages(problemes(contenu_dir, f))

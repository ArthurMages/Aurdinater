import datetime as dt

import pytest

import build
from contenus import ErreurContenu, charger_contenus, lire_contenu


def test_lecture_front_matter(contenu_dir):
    c = lire_contenu(contenu_dir / "articles" / "2026-12-01-article-de-test.md")
    assert c.titre == "Un article de test"
    assert c.type == "article"
    assert c.date == dt.date(2026, 12, 1)
    assert c.tags == ["test", "linux"]


def test_slug_sans_prefixe_de_date(contenu_dir):
    c = lire_contenu(contenu_dir / "articles" / "2026-12-01-article-de-test.md")
    assert c.slug == "article-de-test"
    assert c.url == "articles/article-de-test.html"


def test_front_matter_absent(tmp_path):
    fichier = tmp_path / "sans-entete.md"
    fichier.write_text("# Pas de front matter\n", encoding="utf-8")
    with pytest.raises(ErreurContenu):
        lire_contenu(fichier)


def test_contenus_tries_du_plus_recent_au_plus_ancien(contenu_dir):
    contenus = charger_contenus(contenu_dir)
    assert [c.slug for c in contenus] == ["article-de-test", "fiche-de-test"]


def test_date_en_francais():
    assert build.date_fr(dt.date(2026, 8, 3)) == "3 août 2026"


def test_construction_du_site(contenu_dir, tmp_path):
    sortie = tmp_path / "public"
    stats = build.construire(contenu_dir, sortie)

    assert stats["contenus"] == 2
    for page in ["index.html", "404.html", "articles/article-de-test.html",
                 "fiches/fiche-de-test.html", "categories/linux.html",
                 "auteurs/index.html", "auteurs/testeur.html", "static/style.css", ".nojekyll"]:
        assert (sortie / page).exists(), page

    accueil = (sortie / "index.html").read_text(encoding="utf-8")
    assert "Un article de test" in accueil and "Une fiche de test" in accueil

    article = (sortie / "articles" / "article-de-test.html").read_text(encoding="utf-8")
    assert "<h2" in article and "Contexte" in article
    assert 'href="../static/style.css"' in article
    assert "/edit/main/" in article


def test_construction_vide_la_sortie(contenu_dir, tmp_path):
    sortie = tmp_path / "public"
    sortie.mkdir()
    (sortie / "obsolete.html").write_text("ancien", encoding="utf-8")
    build.construire(contenu_dir, sortie)
    assert not (sortie / "obsolete.html").exists()


def test_html_echappe_dans_le_titre(contenu_dir, tmp_path):
    fichier = contenu_dir / "fiches" / "fiche-de-test.md"
    fichier.write_text(fichier.read_text(encoding="utf-8").replace(
        "Une fiche de test", "<script>alert(1)</script>"), encoding="utf-8")
    sortie = tmp_path / "public"
    build.construire(contenu_dir, sortie)
    assert "<script>alert(1)</script>" not in (sortie / "index.html").read_text(encoding="utf-8")

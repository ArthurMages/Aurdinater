import datetime as dt

import pytest

import build
from contenus import ErreurContenu, charger_contenus, lire_contenu


def autopsie(contenu_dir):
    return lire_contenu(contenu_dir / "autopsies" / "2026-12-01-autopsie-de-test.md")


def test_lecture_front_matter(contenu_dir):
    c = autopsie(contenu_dir)
    assert c.titre == "Une autopsie de test"
    assert (c.type, c.cause, c.severite, c.duree) == ("autopsie", "dns", 2, 90)
    assert c.date == dt.date(2026, 12, 1)
    assert c.temoins == ["temoin-un"]


def test_slug_et_identifiant(contenu_dir):
    c = autopsie(contenu_dir)
    assert c.slug == "autopsie-de-test"
    assert c.identifiant == "2026-12-01-autopsie-de-test"
    assert c.url == "autopsies/autopsie-de-test.html"


def test_nombre_d_indices(contenu_dir):
    e = lire_contenu(contenu_dir / "enquetes" / "enquete-de-test.md")
    assert e.indices == 2 and e.difficulte == 2


def test_front_matter_absent(tmp_path):
    fichier = tmp_path / "sans-entete.md"
    fichier.write_text("# Pas de front matter\n", encoding="utf-8")
    with pytest.raises(ErreurContenu):
        lire_contenu(fichier)


def test_contenus_tries_du_plus_recent_au_plus_ancien(contenu_dir):
    assert [c.slug for c in charger_contenus(contenu_dir)] == ["autopsie-de-test", "enquete-de-test"]


def test_formats_francais():
    assert build.date_fr(dt.date(2026, 8, 3)) == "3 août 2026"
    assert build.duree_fr(45) == "45 min"
    assert build.duree_fr(252) == "4 h 12"
    assert build.duree_fr(120) == "2 h"
    assert build.temoins_fr(0) == "aucun témoin pour l'instant"
    assert build.temoins_fr(1) == "1 témoin a vécu ça"
    assert build.temoins_fr(3) == "3 témoins ont vécu ça"


def test_barometre_classe_par_frequence(contenu_dir):
    a = autopsie(contenu_dir)
    b = lire_contenu(contenu_dir / "autopsies" / "2026-12-01-autopsie-de-test.md")
    b.meta = dict(b.meta, cause="certificat", duree=500)
    classement = build.barometre([a, a, b], {"dns": "DNS", "certificat": "Certificat"})
    assert [l["cle"] for l in classement] == ["dns", "certificat"]
    assert classement[0]["nombre"] == 2 and classement[0]["minutes"] == 180
    assert classement[0]["pourcentage"] == 100 and classement[1]["pourcentage"] == 50


def test_enquete_indices_depliables_et_solution_cachee():
    html = str(build.rendre_enquete("## Le dossier\n\nTexte.\n\n## Indice 1 – Logs\n\nA\n\n## Solution\n\nB\n"))
    assert '<section class="dossier"><h2>Le dossier</h2>' in html
    assert '<details class="indice"><summary>Indice 1 – Logs</summary>' in html
    assert '<details class="solution">' in html and "Votre hypothèse" in html
    assert html.index("Indice 1") < html.index("solution")


def test_titre_d_indice_echappe():
    html = str(build.rendre_enquete("## Indice <script>\n\nA\n"))
    assert "<script>" not in html and "&lt;script&gt;" in html


def test_construction_du_musee(contenu_dir, tmp_path):
    sortie = tmp_path / "public"
    stats = build.construire(contenu_dir, sortie)
    assert stats["contenus"] == 2
    for page in ["index.html", "404.html", "barometre.html", "autopsies/index.html", "enquetes/index.html",
                 "autopsies/autopsie-de-test.html", "enquetes/enquete-de-test.html", "causes/dns.html",
                 "auteurs/index.html", "auteurs/testeur.html", "static/style.css", ".nojekyll"]:
        assert (sortie / page).exists(), page

    accueil = (sortie / "index.html").read_text(encoding="utf-8")
    assert "Une autopsie de test" in accueil and "Une enquête de test" in accueil
    assert "c'est (encore) le DNS" in accueil

    page_autopsie = (sortie / "autopsies" / "autopsie-de-test.html").read_text(encoding="utf-8")
    assert "@temoin-un" in page_autopsie and "J'ai vécu ça" in page_autopsie
    assert "/edit/main/" in page_autopsie and 'href="../static/style.css?v=' in page_autopsie
    assert "enquetes/enquete-de-test.html" in page_autopsie  # lien vers l'enquête dérivée

    page_enquete = (sortie / "enquetes" / "enquete-de-test.html").read_text(encoding="utf-8")
    assert 'class="indice"' in page_enquete and "autopsies/autopsie-de-test.html" in page_enquete
    assert '<textarea id="hypothese"' in page_enquete


def test_seo_flux_et_plan_du_site(contenu_dir, tmp_path):
    import xml.dom.minidom

    sortie = tmp_path / "public"
    build.construire(contenu_dir, sortie)
    flux = xml.dom.minidom.parse(str(sortie / "feed.xml"))
    titres = [e.firstChild.data for e in flux.getElementsByTagName("title")]
    assert "Enquête : Une enquête de test" in titres
    assert "dns" not in flux.getElementsByTagName("entry")[1].toxml()  # l'enquête ne révèle pas sa cause
    plan = (sortie / "sitemap.xml").read_text(encoding="utf-8")
    assert "<loc>https://arthurmages.github.io/Aurdinater/</loc>" in plan and "autopsies/autopsie-de-test.html" in plan
    assert "sitemap.xml" in (sortie / "robots.txt").read_text(encoding="utf-8")
    accueil = (sortie / "index.html").read_text(encoding="utf-8")
    assert 'property="og:title"' in accueil and 'rel="canonical"' in accueil and "favicon.svg" in accueil


def test_navigation_page_courante_et_filtres(contenu_dir, tmp_path):
    sortie = tmp_path / "public"
    build.construire(contenu_dir, sortie)
    salle = (sortie / "autopsies" / "index.html").read_text(encoding="utf-8")
    assert 'href="../autopsies/index.html" aria-current="page"' in salle
    # Une seule autopsie : pas de barre de filtres inutile
    assert 'id="outils"' not in salle


def test_similaires_privilegie_la_meme_cause(contenu_dir):
    a = autopsie(contenu_dir)
    b = lire_contenu(contenu_dir / "autopsies" / "2026-12-01-autopsie-de-test.md")
    c = lire_contenu(contenu_dir / "autopsies" / "2026-12-01-autopsie-de-test.md")
    c.meta = dict(c.meta, cause="certificat")
    assert build.similaires(a, [c, a, b]) == [b, c]


def test_filtres_par_cause_et_difficulte(contenu_dir):
    a = autopsie(contenu_dir)
    e = lire_contenu(contenu_dir / "enquetes" / "enquete-de-test.md")
    assert build.filtres_liste([a, a], "autopsies", {"dns": "DNS"}) == [("dns", "DNS", 2)]
    assert build.filtres_liste([e], "enquetes", {}) == [("2", "Difficulté 2", 1)]


def test_les_pages_de_cause_ne_divulguent_pas_les_enquetes(contenu_dir, tmp_path):
    sortie = tmp_path / "public"
    build.construire(contenu_dir, sortie)
    assert "Une enquête de test" not in (sortie / "causes" / "dns.html").read_text(encoding="utf-8")


def test_construction_vide_la_sortie(contenu_dir, tmp_path):
    sortie = tmp_path / "public"
    sortie.mkdir()
    (sortie / "obsolete.html").write_text("ancien", encoding="utf-8")
    build.construire(contenu_dir, sortie)
    assert not (sortie / "obsolete.html").exists() and sortie.exists()


def test_html_echappe_dans_le_titre(contenu_dir, tmp_path):
    fichier = contenu_dir / "enquetes" / "enquete-de-test.md"
    fichier.write_text(fichier.read_text(encoding="utf-8").replace(
        "Une enquête de test", "<script>alert(1)</script>"), encoding="utf-8")
    sortie = tmp_path / "public"
    build.construire(contenu_dir, sortie)
    assert "<script>alert(1)</script>" not in (sortie / "index.html").read_text(encoding="utf-8")

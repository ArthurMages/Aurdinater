"""Génère le musée des pannes Aurdinater dans public/ à partir de content/.

Tout est calculé ici, au moment de la génération (compteurs, baromètre,
témoins) : le site publié est purement statique, sans back-office.

Usage : python scripts/build.py [--contenu content] [--sortie public]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import math
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from markupsafe import Markup, escape
from xml.sax.saxutils import escape as xml_escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contenus import RACINE, charger_auteurs, charger_config, charger_contenus, sortie_utf8  # noqa: E402

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre"]
EXTENSIONS_MD = ["fenced_code", "tables", "sane_lists", "toc"]
SECTION_H2 = re.compile(r"^##[ \t]+(.+?)[ \t]*$", re.MULTILINE)


def date_fr(d: dt.date) -> str:
    return f"{d.day} {MOIS[d.month - 1]} {d.year}"


def temps_lecture(contenu) -> int:
    return max(1, math.ceil(contenu.mots / 200))


def duree_fr(minutes: int) -> str:
    """252 -> « 4 h 12 », 45 -> « 45 min »."""
    heures, reste = divmod(int(minutes), 60)
    if not heures:
        return f"{reste} min"
    return f"{heures} h {reste:02d}" if reste else f"{heures} h"


def temoins_fr(n: int) -> str:
    if n == 0:
        return "aucun témoin pour l'instant"
    return "1 témoin a vécu ça" if n == 1 else f"{n} témoins ont vécu ça"


def nombre_fr(n: float) -> str:
    return f"{n:,.0f}".replace(",", " ")


def md(texte: str) -> str:
    return markdown.markdown(texte, extensions=EXTENSIONS_MD, output_format="html")


def decouper_sections(corps: str) -> list[tuple[str | None, str]]:
    """Découpe un corps Markdown en (titre de section ## , contenu)."""
    morceaux = SECTION_H2.split(corps)
    sections = [(None, morceaux[0])] if morceaux[0].strip() else []
    sections += list(zip(morceaux[1::2], morceaux[2::2]))
    return sections


def rendre_enquete(corps: str) -> Markup:
    """Indices en blocs dépliables, solution cachée : interactivité 100 % HTML (<details>)."""
    html = []
    for titre, texte in decouper_sections(corps):
        contenu = md(texte)
        if titre is None:
            html.append(contenu)
        elif titre.lower().startswith("indice"):
            html.append(f'<details class="indice"><summary>{escape(titre)}</summary>{contenu}</details>')
        elif titre.lower().startswith("solution"):
            html.append('<div class="hypothese"><label for="hypothese"><strong>Votre hypothèse ?</strong> '
                        "Formulez-la avant d'ouvrir la solution. Pas de triche, la prod vous regarde.</label>"
                        '<textarea id="hypothese" rows="2" placeholder="Je pense que la cause est…"></textarea>'
                        "<small>Rien n'est envoyé ni enregistré : cette note reste dans votre navigateur le temps de la page.</small></div>")
            html.append(f'<details class="solution"><summary>Révéler la solution</summary>{contenu}</details>')
        else:
            html.append(f'<section class="dossier"><h2>{escape(titre)}</h2>{contenu}</section>')
    return Markup("\n".join(html))


def barometre(autopsies: list, causes: dict) -> list[dict]:
    """Classement des causes racines (nombre d'autopsies, minutes cumulées)."""
    nombres = Counter(a.cause for a in autopsies)
    minutes = Counter()
    for a in autopsies:
        minutes[a.cause] += a.duree
    maxi = max(nombres.values(), default=1)
    total = sum(nombres.values()) or 1
    lignes = [{"cle": c, "nom": causes.get(c, c), "nombre": n, "minutes": minutes[c],
               "pourcentage": round(100 * n / maxi), "part": round(100 * n / total)}
              for c, n in nombres.items()]
    return sorted(lignes, key=lambda l: (-l["nombre"], -l["minutes"], l["cle"]))


def creer_environnement(dossier_gabarits: Path) -> Environment:
    env = Environment(
        loader=FileSystemLoader(dossier_gabarits),
        autoescape=select_autoescape(["html"]),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters.update(date_fr=date_fr, lecture=temps_lecture, duree=duree_fr, nombre=nombre_fr, temoins=temoins_fr)
    return env


def ecrire(chemin: Path, html: str) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(html, encoding="utf-8")


def chemin_source(chemin: Path, racine: Path) -> str:
    """Chemin du fichier dans le dépôt, pour les liens d'édition GitHub."""
    try:
        return chemin.resolve().relative_to(racine).as_posix()
    except ValueError:
        return chemin.name


def vider(sortie: Path) -> None:
    """Vide le dossier de sortie sans le supprimer (il peut être ouvert ailleurs, ex. serveur local)."""
    sortie.mkdir(parents=True, exist_ok=True)
    for element in sortie.iterdir():
        if element.is_dir():
            shutil.rmtree(element)
        else:
            element.unlink()


def similaires(autopsie, autopsies: list, nombre: int = 3) -> list:
    """Autres autopsies de la même cause, complétées par les plus récentes."""
    autres = [a for a in autopsies if a is not autopsie]
    meme_cause = [a for a in autres if a.cause == autopsie.cause]
    return (meme_cause + [a for a in autres if a not in meme_cause])[:nombre]


def filtres_liste(contenus: list, mode: str, causes: dict) -> list[tuple[str, str, int]]:
    """Boutons de filtre (valeur, libellé, nombre) d'une salle."""
    if mode == "autopsies":
        compte = Counter(c.cause for c in contenus)
        return [(cle, causes.get(cle, cle), n) for cle, n in sorted(compte.items(), key=lambda x: (-x[1], x[0]))]
    compte = Counter(c.difficulte for c in contenus)
    return [(str(d), f"Difficulté {d}", compte[d]) for d in sorted(compte)]


def flux_atom(contenus: list, auteurs: dict, config: dict) -> str:
    """Flux Atom des dernières entrées du musée (sans révéler la cause des enquêtes)."""
    url = config["url"]
    maj = max((c.date for c in contenus), default=dt.date.today())
    entrees = []
    for c in contenus[:20]:
        resume = str(c.meta.get("summary", ""))
        if c.type == "autopsie":
            resume = f"[SEV-{c.severite} · {c.cause}] {resume}"
        titre = ("Enquête : " if c.type == "enquete" else "") + c.titre
        entrees.append(
            "  <entry>\n"
            f"    <title>{xml_escape(titre)}</title>\n"
            f'    <link href="{url}{c.url}"/>\n'
            f"    <id>{url}{c.url}</id>\n"
            f"    <updated>{c.date.isoformat()}T00:00:00Z</updated>\n"
            f"    <author><name>{xml_escape(auteurs[c.meta['author']].nom)}</name></author>\n"
            f"    <summary>{xml_escape(resume)}</summary>\n"
            "  </entry>")
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="fr">\n'
        f"  <title>{xml_escape(config['title'])} : nouvelles pannes exposées</title>\n"
        f"  <subtitle>{xml_escape(config['tagline'])}</subtitle>\n"
        f'  <link href="{url}feed.xml" rel="self"/>\n'
        f'  <link href="{url}"/>\n'
        f"  <id>{url}</id>\n"
        f"  <updated>{maj.isoformat()}T00:00:00Z</updated>\n"
        + "\n".join(entrees) + "\n</feed>\n")


def plan_du_site(chemins: list[str], url: str) -> str:
    lignes = "\n".join(f"  <url><loc>{url}{'' if c == 'index.html' else c}</loc></url>" for c in sorted(chemins))
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + lignes + "\n</urlset>\n")


def construire(contenu_dir: Path, sortie: Path, racine: Path = RACINE) -> dict:
    """Génère le musée complet dans `sortie` et renvoie quelques statistiques."""
    config = charger_config(racine)
    contenus = charger_contenus(contenu_dir)
    auteurs = charger_auteurs(contenu_dir)
    autopsies = [c for c in contenus if c.type == "autopsie"]
    enquetes = [c for c in contenus if c.type == "enquete"]

    # Liens auteurs et autopsie source <-> enquêtes
    par_identifiant = {a.identifiant: a for a in autopsies}
    for c in contenus:
        auteurs[c.meta["author"]].contenus.append(c)
    for e in enquetes:
        source = par_identifiant.get(str(e.meta.get("source", "")))
        if source:
            e.source_contenu = source
            source.enquetes.append(e)

    stats = {
        "autopsies": len(autopsies),
        "enquetes": len(enquetes),
        "heures": sum(a.duree for a in autopsies) / 60,
        "temoins": sum(len(a.temoins) for a in autopsies),
    }
    classement = barometre(autopsies, config["causes"])

    env = creer_environnement(racine / "templates")
    # Empreinte de la feuille de style : le navigateur recharge le CSS dès qu'il change
    version_css = hashlib.sha256((racine / "static" / "style.css").read_bytes()).hexdigest()[:10]
    commun = {"site": config, "auteurs": auteurs, "genere_le": dt.date.today(), "stats": stats,
              "version_css": version_css, "mode": None}

    vider(sortie)
    pages: list[str] = []

    def page(chemin: str, gabarit: str, **variables) -> None:
        racine_rel = "../" * chemin.count("/")
        ecrire(sortie / chemin, env.get_template(gabarit).render(
            **{**commun, **variables}, racine=racine_rel, page_courante=chemin))
        pages.append(chemin)

    # Accueil : la vitrine est l'autopsie la plus récente, le journal les dernières entrées
    page("index.html", "index.html", vitrine=autopsies[0] if autopsies else None,
         autopsies=autopsies[1:6], enquetes=enquetes[:4], barometre=classement[:6], journal=contenus[:6])

    # Salles du musée, avec filtres et tri côté client (amélioration progressive)
    page("autopsies/index.html", "liste.html", titre="Autopsies",
         sous_titre="Des pannes réelles, racontées sans coupable.", contenus=autopsies,
         mode="autopsies", filtres=filtres_liste(autopsies, "autopsies", config["causes"]))
    page("enquetes/index.html", "liste.html", titre="Enquêtes",
         sous_titre="Trouvez la cause avant d'ouvrir la solution.", contenus=enquetes,
         mode="enquetes", filtres=filtres_liste(enquetes, "enquetes", config["causes"]))
    page("barometre.html", "barometre.html", barometre=classement)

    for c in autopsies:
        page(c.url, "autopsie.html", c=c, auteur=auteurs[c.meta["author"]], html=Markup(md(c.corps)),
             source=chemin_source(c.chemin, racine), similaires=similaires(c, autopsies))
    for c in enquetes:
        page(c.url, "enquete.html", c=c, auteur=auteurs[c.meta["author"]], html=rendre_enquete(c.corps),
             source=chemin_source(c.chemin, racine))

    for cle, nom in config["causes"].items():
        page(f"causes/{cle}.html", "liste.html", titre=f"Cause : {nom}",
             sous_titre=f"Pannes dont la cause racine est « {nom} ».",
             contenus=[a for a in autopsies if a.cause == cle])  # pas d'enquête : ce serait divulgâcher

    liste_auteurs = sorted(auteurs.values(), key=lambda a: a.nom)
    page("auteurs/index.html", "auteurs.html", liste_auteurs=liste_auteurs)
    for a in liste_auteurs:
        page(a.url, "liste.html", titre=a.nom, sous_titre=a.meta.get("bio", ""), contenus=a.contenus)

    # La 404 est servie par GitHub Pages depuis n'importe quel chemin : liens absolus
    ecrire(sortie / "404.html", env.get_template("404.html").render(
        **commun, racine=config["url"], page_courante="404.html"))

    # Flux Atom, plan du site et consignes aux robots d'indexation
    ecrire(sortie / "feed.xml", flux_atom(contenus, auteurs, config))
    ecrire(sortie / "sitemap.xml", plan_du_site(pages, config["url"]))
    ecrire(sortie / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {config['url']}sitemap.xml\n")

    shutil.copytree(racine / "static", sortie / "static")
    if (contenu_dir / "images").is_dir():
        shutil.copytree(contenu_dir / "images", sortie / "images")
    (sortie / ".nojekyll").touch()

    return {"contenus": len(contenus), "auteurs": len(auteurs), "pages": len(list(sortie.rglob("*.html")))}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Génère le musée des pannes Aurdinater.")
    parser.add_argument("--contenu", type=Path, default=RACINE / "content", help="dossier des contenus")
    parser.add_argument("--sortie", type=Path, default=RACINE / "public", help="dossier de sortie")
    args = parser.parse_args(argv)
    stats = construire(args.contenu, args.sortie)
    print(f"Musée généré dans {args.sortie} : {stats['contenus']} contenus, "
          f"{stats['auteurs']} auteurs, {stats['pages']} pages HTML.")
    return 0


if __name__ == "__main__":
    sortie_utf8()
    sys.exit(main())

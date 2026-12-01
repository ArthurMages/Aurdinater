"""Génère le musée des pannes Aurdinater dans public/ à partir de content/.

Tout est calculé ici, au moment de la génération (compteurs, baromètre,
témoins) : le site publié est purement statique, sans back-office.

Usage : python scripts/build.py [--contenu content] [--sortie public]
"""
from __future__ import annotations

import argparse
import datetime as dt
import math
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from markupsafe import Markup, escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contenus import RACINE, charger_auteurs, charger_config, charger_contenus  # noqa: E402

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
            html.append('<div class="hypothese"><strong>Votre hypothèse ?</strong> Formulez-la avant '
                        "d'ouvrir la solution. Pas de triche, la prod vous regarde.</div>")
            html.append(f'<details class="solution"><summary>🔓 Révéler la solution</summary>{contenu}</details>')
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
    lignes = [{"cle": c, "nom": causes.get(c, c), "nombre": n, "minutes": minutes[c],
               "pourcentage": round(100 * n / maxi)}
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
    commun = {"site": config, "auteurs": auteurs, "genere_le": dt.date.today(), "stats": stats}

    vider(sortie)

    def page(chemin: str, gabarit: str, **variables) -> None:
        racine_rel = "../" * chemin.count("/")
        ecrire(sortie / chemin, env.get_template(gabarit).render(**commun, racine=racine_rel, **variables))

    # Accueil : la panne de la semaine est l'autopsie la plus récente
    page("index.html", "index.html", vitrine=autopsies[0] if autopsies else None,
         autopsies=autopsies[1:6], enquetes=enquetes[:4], barometre=classement[:6])

    # Salles du musée
    page("autopsies/index.html", "liste.html", titre="🩻 Autopsies",
         sous_titre="Des pannes réelles, racontées sans coupable.", contenus=autopsies)
    page("enquetes/index.html", "liste.html", titre="🕵️ Enquêtes",
         sous_titre="Trouvez la cause avant d'ouvrir la solution.", contenus=enquetes)
    page("barometre.html", "barometre.html", barometre=classement)

    for c in autopsies:
        page(c.url, "autopsie.html", c=c, auteur=auteurs[c.meta["author"]], html=Markup(md(c.corps)),
             source=chemin_source(c.chemin, racine))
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
    ecrire(sortie / "404.html", env.get_template("404.html").render(**commun, racine=config["url"]))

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
    sys.exit(main())

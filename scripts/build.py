"""Génère le site statique d'Aurdinater dans public/ à partir de content/.

Usage : python scripts/build.py [--contenu content] [--sortie public]
"""
from __future__ import annotations

import argparse
import datetime as dt
import math
import shutil
import sys
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contenus import RACINE, charger_auteurs, charger_config, charger_contenus  # noqa: E402

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre"]
EXTENSIONS_MD = ["fenced_code", "tables", "sane_lists", "toc"]


def date_fr(d: dt.date) -> str:
    return f"{d.day} {MOIS[d.month - 1]} {d.year}"


def temps_lecture(contenu) -> int:
    return max(1, math.ceil(contenu.mots / 200))


def creer_environnement(dossier_gabarits: Path) -> Environment:
    env = Environment(
        loader=FileSystemLoader(dossier_gabarits),
        autoescape=select_autoescape(["html"]),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["date_fr"] = date_fr
    env.filters["lecture"] = temps_lecture
    return env


def ecrire(chemin: Path, html: str) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(html, encoding="utf-8")


def chemin_source(chemin: Path, racine: Path) -> str:
    """Chemin du fichier source dans le dépôt, pour le lien « Proposer une modification »."""
    try:
        return chemin.resolve().relative_to(racine).as_posix()
    except ValueError:
        return chemin.name


def construire(contenu_dir: Path, sortie: Path, racine: Path = RACINE) -> dict:
    """Génère le site complet dans `sortie` et renvoie quelques statistiques."""
    config = charger_config(racine)
    contenus = charger_contenus(contenu_dir)
    auteurs = charger_auteurs(contenu_dir)
    for c in contenus:
        auteurs[c.meta["author"]].contenus.append(c)

    env = creer_environnement(racine / "templates")
    commun = {"site": config, "auteurs": auteurs, "genere_le": dt.date.today()}

    if sortie.exists():
        shutil.rmtree(sortie)
    sortie.mkdir(parents=True)

    # Page d'accueil
    top = sorted((a for a in auteurs.values() if a.contenus), key=lambda a: (-len(a.contenus), a.nom))[:5]
    ecrire(sortie / "index.html", env.get_template("index.html").render(
        **commun, racine="", contenus=contenus, top_auteurs=top))

    # Une page par contenu
    for c in contenus:
        html = markdown.markdown(c.corps, extensions=EXTENSIONS_MD, output_format="html")
        ecrire(sortie / c.url, env.get_template("contenu.html").render(
            **commun, racine="../", c=c, auteur=auteurs[c.meta["author"]], html=html,
            source=chemin_source(c.chemin, racine)))

    # Une page par catégorie
    for cle, nom in config["categories"].items():
        selection = [c for c in contenus if c.meta.get("category") == cle]
        ecrire(sortie / "categories" / f"{cle}.html", env.get_template("liste.html").render(
            **commun, racine="../", titre=nom, sous_titre=f"Publications de la catégorie {nom}",
            contenus=selection))

    # Auteurs
    liste = sorted(auteurs.values(), key=lambda a: a.nom)
    ecrire(sortie / "auteurs" / "index.html", env.get_template("auteurs.html").render(
        **commun, racine="../", liste_auteurs=liste))
    for a in liste:
        ecrire(sortie / a.url, env.get_template("liste.html").render(
            **commun, racine="../", titre=a.nom, sous_titre=a.meta.get("bio", ""), contenus=a.contenus))

    # Page 404 servie par GitHub Pages depuis n'importe quel chemin : liens absolus
    ecrire(sortie / "404.html", env.get_template("404.html").render(**commun, racine=config["url"]))

    # Ressources statiques
    shutil.copytree(racine / "static", sortie / "static")
    if (contenu_dir / "images").is_dir():
        shutil.copytree(contenu_dir / "images", sortie / "images")
    (sortie / ".nojekyll").touch()

    return {"contenus": len(contenus), "auteurs": len(auteurs), "pages": len(list(sortie.rglob("*.html")))}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Génère le site statique d'Aurdinater.")
    parser.add_argument("--contenu", type=Path, default=RACINE / "content", help="dossier des contenus")
    parser.add_argument("--sortie", type=Path, default=RACINE / "public", help="dossier de sortie")
    args = parser.parse_args(argv)
    stats = construire(args.contenu, args.sortie)
    print(f"Site généré dans {args.sortie} : {stats['contenus']} contenus, "
          f"{stats['auteurs']} auteurs, {stats['pages']} pages HTML.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

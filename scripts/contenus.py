"""Lecture des contenus du musée Aurdinater (autopsies, enquêtes, auteurs).

Module partagé par le générateur (build.py) et le validateur (validate.py).
"""
from __future__ import annotations

import datetime as dt
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
TYPES = {"autopsie": "autopsies", "enquete": "enquetes"}
TYPES_DATES = {"autopsie"}  # types dont le nom de fichier est préfixé par la date
FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", re.DOTALL)


class ErreurContenu(Exception):
    """Contenu illisible (front matter absent ou YAML invalide)."""


@dataclass
class Contenu:
    chemin: Path
    meta: dict
    corps: str
    # Liens calculés par le générateur entre autopsies et enquêtes
    source_contenu: "Contenu | None" = None
    enquetes: list = field(default_factory=list)

    @property
    def identifiant(self) -> str:
        """Nom du fichier sans extension : sert de référence (champ `source`)."""
        return self.chemin.stem

    @property
    def slug(self) -> str:
        return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", self.chemin.stem)

    @property
    def type(self) -> str:
        return str(self.meta.get("type", ""))

    @property
    def titre(self) -> str:
        return str(self.meta.get("title", self.slug))

    @property
    def cause(self) -> str:
        return str(self.meta.get("cause", ""))

    @property
    def date(self) -> dt.date:
        valeur = self.meta.get("date")
        if isinstance(valeur, dt.datetime):
            return valeur.date()
        if isinstance(valeur, dt.date):
            return valeur
        return dt.date.fromisoformat(str(valeur))

    @property
    def tags(self) -> list[str]:
        return [str(t) for t in (self.meta.get("tags") or [])]

    @property
    def temoins(self) -> list[str]:
        return [str(t) for t in (self.meta.get("temoins") or [])]

    @property
    def severite(self) -> int:
        return int(self.meta.get("severite", 4))

    @property
    def duree(self) -> int:
        """Durée d'indisponibilité en minutes."""
        return int(self.meta.get("duree", 0) or 0)

    @property
    def difficulte(self) -> int:
        return int(self.meta.get("difficulte", 1))

    @property
    def indices(self) -> int:
        """Nombre de sections « ## Indice » d'une enquête."""
        return len(re.findall(r"^##[ 	]+indice", self.corps, re.IGNORECASE | re.MULTILINE))

    @property
    def mots(self) -> int:
        return len(re.findall(r"\w+", self.corps))

    @property
    def url(self) -> str:
        return f"{TYPES.get(self.type, 'autopsies')}/{self.slug}.html"


@dataclass
class Auteur:
    login: str
    meta: dict
    contenus: list = field(default_factory=list)

    @property
    def nom(self) -> str:
        return str(self.meta.get("name", self.login))

    @property
    def url(self) -> str:
        return f"auteurs/{self.login}.html"


def lire_contenu(chemin: Path) -> Contenu:
    texte = chemin.read_text(encoding="utf-8")
    m = FRONT_MATTER.match(texte)
    if not m:
        raise ErreurContenu(f"{chemin.name} : front matter YAML absent (le fichier doit commencer par ---)")
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as exc:
        raise ErreurContenu(f"{chemin.name} : front matter YAML invalide ({exc})") from exc
    if not isinstance(meta, dict):
        raise ErreurContenu(f"{chemin.name} : le front matter doit être un dictionnaire YAML")
    return Contenu(chemin=chemin, meta=meta, corps=m.group(2))


def lire_front_matter(texte: str) -> dict:
    """Front matter d'un texte (utile pour comparer deux versions d'un fichier)."""
    m = FRONT_MATTER.match(texte)
    if not m:
        return {}
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return {}
    return meta if isinstance(meta, dict) else {}


def fichiers_contenus(dossier: Path) -> list[Path]:
    fichiers = []
    for sous_dossier in TYPES.values():
        fichiers.extend(sorted((dossier / sous_dossier).glob("*.md")))
    return fichiers


def charger_contenus(dossier: Path) -> list[Contenu]:
    contenus = [lire_contenu(f) for f in fichiers_contenus(dossier)]
    return sorted(contenus, key=lambda c: (c.date, c.titre), reverse=True)


def charger_auteurs(dossier: Path) -> dict[str, Auteur]:
    auteurs = {}
    for fichier in sorted((dossier / "auteurs").glob("*.yml")):
        meta = yaml.safe_load(fichier.read_text(encoding="utf-8")) or {}
        auteurs[fichier.stem] = Auteur(login=fichier.stem, meta=meta)
    return auteurs


def charger_config(racine: Path = RACINE) -> dict:
    return yaml.safe_load((racine / "site.yml").read_text(encoding="utf-8"))


def sortie_utf8() -> None:
    """Écrit la console en UTF-8, même sous Windows où elle est souvent en cp1252 (symboles ℹ, ✅…)."""
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")

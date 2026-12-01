"""Pré-traitement n°1 : validation du format et des métadonnées des contributions."""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

import yaml

from contenus import TYPES, Contenu, ErreurContenu, lire_contenu
from rapport import AVERTISSEMENT, ERREUR, Probleme

NOM = "format"
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NOM_ARTICLE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(.+)$")
CHAMPS_OBLIGATOIRES = ["title", "type", "author", "date", "category", "summary"]
LONGUEURS = {"article": (300, 5000), "fiche": (80, 1200)}
TAGS_MAX = 5
RESUME_MAX = 300
TITRE_MAX = 120


def _p(niveau: str, fichier: str, message: str) -> Probleme:
    return Probleme(niveau, fichier, message, NOM)


def controler_contenu(c: Contenu, rel: str, dossier_type: str, config: dict, auteurs: set[str]) -> list[Probleme]:
    pbs: list[Probleme] = []
    meta = c.meta

    manquants = [champ for champ in CHAMPS_OBLIGATOIRES if not meta.get(champ)]
    if manquants:
        pbs.append(_p(ERREUR, rel, f"champ(s) obligatoire(s) manquant(s) : {', '.join(manquants)}"))

    # Type cohérent avec le dossier
    type_attendu = next(t for t, d in TYPES.items() if d == dossier_type)
    if meta.get("type") and meta["type"] != type_attendu:
        pbs.append(_p(ERREUR, rel, f"type « {meta['type']} » incohérent avec le dossier {dossier_type}/ (attendu : {type_attendu})"))

    # Nom de fichier en kebab-case, préfixé par la date pour les articles
    stem = c.chemin.stem
    date_nom = None
    if type_attendu == "article":
        m = NOM_ARTICLE.match(stem)
        if not m:
            pbs.append(_p(ERREUR, rel, "le nom d'un article doit être AAAA-MM-JJ-<slug>.md"))
        else:
            date_nom, stem = m.group(1), m.group(2)
    if not SLUG.match(stem):
        pbs.append(_p(ERREUR, rel, f"slug « {stem} » invalide : minuscules, chiffres et tirets uniquement"))

    # Date
    if meta.get("date"):
        try:
            date = c.date
        except (TypeError, ValueError):
            pbs.append(_p(ERREUR, rel, f"date « {meta['date']} » invalide (format AAAA-MM-JJ attendu)"))
        else:
            if date_nom and date_nom != date.isoformat():
                pbs.append(_p(ERREUR, rel, f"la date du nom de fichier ({date_nom}) diffère du champ date ({date})"))
            if date > dt.date.today():
                pbs.append(_p(AVERTISSEMENT, rel, f"date dans le futur ({date})"))

    # Catégorie, auteur, titre, résumé, tags
    if meta.get("category") and meta["category"] not in config["categories"]:
        pbs.append(_p(ERREUR, rel, f"catégorie « {meta['category']} » inconnue (autorisées : {', '.join(config['categories'])})"))
    if meta.get("author") and str(meta["author"]) not in auteurs:
        pbs.append(_p(ERREUR, rel, f"auteur « {meta['author']} » sans fiche content/auteurs/{meta['author']}.yml"))
    if len(str(meta.get("title", ""))) > TITRE_MAX:
        pbs.append(_p(ERREUR, rel, f"titre trop long ({len(str(meta['title']))} > {TITRE_MAX} caractères)"))
    if len(str(meta.get("summary", ""))) > RESUME_MAX:
        pbs.append(_p(ERREUR, rel, f"résumé trop long ({len(str(meta['summary']))} > {RESUME_MAX} caractères)"))

    tags = meta.get("tags") or []
    if not isinstance(tags, list):
        pbs.append(_p(ERREUR, rel, "tags doit être une liste, ex. : [linux, incident]"))
    else:
        if len(tags) > TAGS_MAX:
            pbs.append(_p(ERREUR, rel, f"{len(tags)} tags (maximum {TAGS_MAX})"))
        invalides = [str(t) for t in tags if not SLUG.match(str(t))]
        if invalides:
            pbs.append(_p(ERREUR, rel, f"tag(s) invalide(s) : {', '.join(invalides)} (minuscules et tirets)"))

    # Longueur du contenu
    if type_attendu in LONGUEURS:
        mini, maxi = LONGUEURS[type_attendu]
        if not mini <= c.mots <= maxi:
            pbs.append(_p(ERREUR, rel, f"{c.mots} mots : un(e) {type_attendu} doit en compter entre {mini} et {maxi}"))
    return pbs


def controler_auteur(chemin: Path, rel: str) -> list[Probleme]:
    try:
        meta = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        return [_p(ERREUR, rel, f"YAML invalide ({exc})")]
    if not isinstance(meta, dict):
        return [_p(ERREUR, rel, "la fiche auteur doit être un dictionnaire YAML")]
    pbs = []
    for champ in ("name", "github", "bio"):
        if not meta.get(champ):
            pbs.append(_p(ERREUR, rel, f"champ « {champ} » manquant"))
    if meta.get("github") and str(meta["github"]) != chemin.stem:
        pbs.append(_p(ERREUR, rel, f"le champ github ({meta['github']}) doit correspondre au nom du fichier ({chemin.stem})"))
    return pbs


def controler(fichiers: list[Path], contenu_dir: Path, racine: Path, config: dict) -> list[Probleme]:
    auteurs = {f.stem for f in (contenu_dir / "auteurs").glob("*.yml")}
    pbs: list[Probleme] = []
    for f in fichiers:
        rel = f.relative_to(racine).as_posix()
        try:
            parties = f.relative_to(contenu_dir).parts
        except ValueError:
            continue  # hors de content/ : relève du contrôle de périmètre
        dossier = parties[0] if len(parties) > 1 else ""

        if dossier in TYPES.values() and len(parties) == 2 and f.suffix == ".md":
            try:
                c = lire_contenu(f)
            except ErreurContenu as exc:
                pbs.append(_p(ERREUR, rel, str(exc)))
                continue
            pbs.extend(controler_contenu(c, rel, dossier, config, auteurs))
        elif dossier == "auteurs" and len(parties) == 2 and f.suffix == ".yml":
            pbs.extend(controler_auteur(f, rel))
        elif dossier == "images":
            continue  # contrôlées par le pré-traitement sécurité
        else:
            pbs.append(_p(ERREUR, rel, "emplacement non prévu (voir l'arborescence dans CONTRIBUTING.md)"))
    return pbs

"""Pré-traitement n°1 : validation du format et des métadonnées des contributions."""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

import yaml

from contenus import TYPES, TYPES_DATES, Contenu, ErreurContenu, lire_contenu
from rapport import AVERTISSEMENT, ERREUR, Probleme

NOM = "format"
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LOGIN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
NOM_DATE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(.+)$")
SLUGS_RESERVES = {"index"}
CHAMPS_COMMUNS = ["title", "type", "author", "date", "cause", "summary"]
CHAMPS_PAR_TYPE = {"autopsie": ["severite", "duree"], "enquete": ["difficulte"]}
SECTIONS_AUTOPSIE = ["chronologie", "cause racine", "actions"]
LONGUEURS = {"autopsie": (300, 5000), "enquete": (150, 3000)}
TAGS_MAX = 5
RESUME_MAX = 300
TITRE_MAX = 120
DUREE_MAX = 60 * 24 * 30  # un mois d'indisponibilité


def _p(niveau: str, fichier: str, message: str) -> Probleme:
    return Probleme(niveau, fichier, message, NOM)


def titres_sections(corps: str) -> list[str]:
    return [t.strip().lower() for t in re.findall(r"^##[ \t]+(.+)$", corps, re.MULTILINE)]


def _entier(meta: dict, champ: str, mini: int, maxi: int, rel: str, pbs: list) -> None:
    valeur = meta.get(champ)
    if valeur is None:
        return
    if isinstance(valeur, bool) or not isinstance(valeur, int) or not mini <= valeur <= maxi:
        pbs.append(_p(ERREUR, rel, f"{champ} doit être un entier entre {mini} et {maxi} (reçu : {valeur!r})"))


def controler_structure(c: Contenu, type_: str, rel: str, autopsies: set[str]) -> list[Probleme]:
    pbs = []
    sections = titres_sections(c.corps)
    if type_ == "autopsie":
        for attendue in SECTIONS_AUTOPSIE:
            if not any(s.startswith(attendue) for s in sections):
                pbs.append(_p(ERREUR, rel, f"section « ## {attendue.capitalize()}… » manquante"))
    else:
        if not any(s.startswith("indice") for s in sections):
            pbs.append(_p(ERREUR, rel, "une enquête doit contenir au moins une section « ## Indice … »"))
        solutions = [s for s in sections if s.startswith("solution")]
        if len(solutions) != 1:
            pbs.append(_p(ERREUR, rel, "une enquête doit contenir exactement une section « ## Solution »"))
        elif not sections[-1].startswith("solution"):
            pbs.append(_p(ERREUR, rel, "la section « ## Solution » doit être la dernière"))
        source = c.meta.get("source")
        if source and str(source) not in autopsies:
            pbs.append(_p(ERREUR, rel, f"source « {source} » : aucune autopsie content/autopsies/{source}.md"))
    return pbs


def controler_contenu(c: Contenu, rel: str, dossier: str, config: dict, auteurs: set[str], autopsies: set[str]) -> list[Probleme]:
    pbs: list[Probleme] = []
    meta = c.meta
    type_attendu = next(t for t, d in TYPES.items() if d == dossier)

    manquants = [ch for ch in CHAMPS_COMMUNS + CHAMPS_PAR_TYPE[type_attendu] if meta.get(ch) in (None, "")]
    if manquants:
        pbs.append(_p(ERREUR, rel, f"champ(s) obligatoire(s) manquant(s) : {', '.join(manquants)}"))
    if meta.get("type") and meta["type"] != type_attendu:
        pbs.append(_p(ERREUR, rel, f"type « {meta['type']} » incohérent avec le dossier {dossier}/ (attendu : {type_attendu})"))

    # Nom de fichier : kebab-case, préfixé par la date pour les autopsies
    stem, date_nom = c.chemin.stem, None
    if type_attendu in TYPES_DATES:
        m = NOM_DATE.match(stem)
        if not m:
            pbs.append(_p(ERREUR, rel, f"le nom d'un(e) {type_attendu} doit être AAAA-MM-JJ-<slug>.md"))
        else:
            date_nom, stem = m.group(1), m.group(2)
    if not SLUG.match(stem):
        pbs.append(_p(ERREUR, rel, f"slug « {stem} » invalide : minuscules, chiffres et tirets uniquement"))
    elif stem in SLUGS_RESERVES:
        pbs.append(_p(ERREUR, rel, f"slug « {stem} » réservé par le site"))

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

    if meta.get("cause") and meta["cause"] not in config["causes"]:
        pbs.append(_p(ERREUR, rel, f"cause « {meta['cause']} » inconnue (autorisées : {', '.join(config['causes'])})"))
    if meta.get("author") and str(meta["author"]) not in auteurs:
        pbs.append(_p(ERREUR, rel, f"auteur « {meta['author']} » sans fiche content/auteurs/{meta['author']}.yml"))
    if len(str(meta.get("title", ""))) > TITRE_MAX:
        pbs.append(_p(ERREUR, rel, f"titre trop long (> {TITRE_MAX} caractères)"))
    if len(str(meta.get("summary", ""))) > RESUME_MAX:
        pbs.append(_p(ERREUR, rel, f"résumé trop long (> {RESUME_MAX} caractères)"))

    if type_attendu == "autopsie":
        _entier(meta, "severite", 1, 4, rel, pbs)
        _entier(meta, "duree", 0, DUREE_MAX, rel, pbs)
        temoins = meta.get("temoins") or []
        if not isinstance(temoins, list):
            pbs.append(_p(ERREUR, rel, "temoins doit être une liste d'identifiants GitHub, ex. : [mon-login]"))
        else:
            invalides = [str(t) for t in temoins if not LOGIN.match(str(t))]
            if invalides:
                pbs.append(_p(ERREUR, rel, f"identifiant(s) GitHub invalide(s) dans temoins : {', '.join(invalides)}"))
            if len(set(map(str, temoins))) != len(temoins):
                pbs.append(_p(ERREUR, rel, "un même témoin apparaît plusieurs fois"))
    else:
        _entier(meta, "difficulte", 1, 3, rel, pbs)

    tags = meta.get("tags") or []
    if not isinstance(tags, list):
        pbs.append(_p(ERREUR, rel, "tags doit être une liste, ex. : [dns, migration]"))
    else:
        if len(tags) > TAGS_MAX:
            pbs.append(_p(ERREUR, rel, f"{len(tags)} tags (maximum {TAGS_MAX})"))
        invalides = [str(t) for t in tags if not SLUG.match(str(t))]
        if invalides:
            pbs.append(_p(ERREUR, rel, f"tag(s) invalide(s) : {', '.join(invalides)} (minuscules et tirets)"))

    mini, maxi = LONGUEURS[type_attendu]
    if not mini <= c.mots <= maxi:
        pbs.append(_p(ERREUR, rel, f"{c.mots} mots : un(e) {type_attendu} doit en compter entre {mini} et {maxi}"))

    pbs.extend(controler_structure(c, type_attendu, rel, autopsies))
    return pbs


def controler_auteur(chemin: Path, rel: str) -> list[Probleme]:
    try:
        meta = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        return [_p(ERREUR, rel, f"YAML invalide ({exc})")]
    if not isinstance(meta, dict):
        return [_p(ERREUR, rel, "la fiche auteur doit être un dictionnaire YAML")]
    pbs = [_p(ERREUR, rel, f"champ « {champ} » manquant") for champ in ("name", "github", "bio") if not meta.get(champ)]
    if meta.get("github") and str(meta["github"]) != chemin.stem:
        pbs.append(_p(ERREUR, rel, f"le champ github ({meta['github']}) doit correspondre au nom du fichier ({chemin.stem})"))
    return pbs


def controler(fichiers: list[Path], contenu_dir: Path, racine: Path, config: dict) -> list[Probleme]:
    auteurs = {f.stem for f in (contenu_dir / "auteurs").glob("*.yml")}
    autopsies = {f.stem for f in (contenu_dir / TYPES["autopsie"]).glob("*.md")}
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
            pbs.extend(controler_contenu(c, rel, dossier, config, auteurs, autopsies))
        elif dossier == "auteurs" and len(parties) == 2 and f.suffix == ".yml":
            pbs.extend(controler_auteur(f, rel))
        elif dossier == "images":
            continue  # contrôlées par le pré-traitement sécurité
        else:
            pbs.append(_p(ERREUR, rel, "emplacement non prévu (voir l'arborescence dans CONTRIBUTING.md)"))
    return pbs

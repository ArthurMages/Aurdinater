"""Pré-traitements n°10 et n°11 : score de qualité indicatif et détection de doublons."""
from __future__ import annotations

import difflib
import re
from pathlib import Path

from contenus import TYPES, Contenu, ErreurContenu, fichiers_contenus, lire_contenu
from rapport import AVERTISSEMENT, ERREUR, Probleme

NOM = "doublons"
SEUIL_TITRE = 0.85
SEUIL_TEXTE = 0.5
TAILLE_NGRAMME = 5


def normaliser(texte: str) -> list[str]:
    return re.findall(r"\w+", texte.lower())


def ngrammes(texte: str, n: int = TAILLE_NGRAMME) -> set[tuple[str, ...]]:
    mots = normaliser(texte)
    return {tuple(mots[i:i + n]) for i in range(len(mots) - n + 1)}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def similarite_titres(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, " ".join(normaliser(a)), " ".join(normaliser(b))).ratio()


def score_qualite(c: Contenu) -> int:
    """Score indicatif sur 100, fondé uniquement sur des critères objectifs."""
    score = 0
    seuil_long = 600 if c.type == "autopsie" else 250
    score += 20 if c.mots >= seuil_long else 10
    sections = len(re.findall(r"^##\s", c.corps, re.MULTILINE))
    score += 20 if sections >= 3 else 10 if sections else 0
    score += 15 if "```" in c.corps else 0
    resume = str(c.meta.get("summary", ""))
    score += 15 if 50 <= len(resume) <= 300 else 5 if resume else 0
    score += 10 if 2 <= len(c.tags) <= 5 else 0
    score += 10 if re.search(r"\]\(https?://", c.corps) else 0
    score += 10 if re.search(r"^\s*(?:[-*]|\d+\.)\s", c.corps, re.MULTILINE) else 0
    return score


def _contenus_a_controler(fichiers: list[Path], contenu_dir: Path) -> list[Contenu]:
    resultat = []
    for f in fichiers:
        try:
            parties = f.relative_to(contenu_dir).parts
        except ValueError:
            continue
        if len(parties) == 2 and parties[0] in TYPES.values() and f.suffix == ".md":
            try:
                resultat.append(lire_contenu(f))
            except ErreurContenu:
                continue  # déjà signalé par le contrôle de format
    return resultat


def scores(fichiers: list[Path], contenu_dir: Path, racine: Path) -> dict[str, int]:
    return {c.chemin.relative_to(racine).as_posix(): score_qualite(c)
            for c in _contenus_a_controler(fichiers, contenu_dir)}


def controler(fichiers: list[Path], contenu_dir: Path, racine: Path, config: dict) -> list[Probleme]:
    nouveaux = _contenus_a_controler(fichiers, contenu_dir)
    existants = []
    for f in fichiers_contenus(contenu_dir):
        try:
            existants.append(lire_contenu(f))
        except ErreurContenu:
            continue

    pbs: list[Probleme] = []
    for c in nouveaux:
        rel = c.chemin.relative_to(racine).as_posix()
        grammes = ngrammes(c.corps)
        for autre in existants:
            if autre.chemin.resolve() == c.chemin.resolve():
                continue
            autre_rel = autre.chemin.relative_to(racine).as_posix()
            if autre.slug == c.slug:
                pbs.append(Probleme(ERREUR, rel, f"slug « {c.slug} » déjà utilisé par {autre_rel}", NOM))
                continue
            if (s := similarite_titres(c.titre, autre.titre)) >= SEUIL_TITRE:
                pbs.append(Probleme(AVERTISSEMENT, rel, f"titre très proche de {autre_rel} ({s:.0%})", NOM))
            if (j := jaccard(grammes, ngrammes(autre.corps))) >= SEUIL_TEXTE:
                pbs.append(Probleme(AVERTISSEMENT, rel, f"texte similaire à {j:.0%} à {autre_rel} : doublon ou copie ?", NOM))
    return pbs

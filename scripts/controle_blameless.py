"""Pré-traitement n°8 : détection des récits accusateurs (culture blameless).

Uniquement des avertissements : le contexte (citation, négation) compte,
la décision revient au conservateur.
"""
from __future__ import annotations

import re
from pathlib import Path

from contenus import TYPES
from rapport import AVERTISSEMENT, Probleme

NOM = "blameless"
BLOC_CODE = re.compile(r"```.*?```", re.DOTALL)
MENTION = re.compile(r"(?<![\w/@])@([A-Za-z0-9][A-Za-z0-9-]{0,38})\b")


def charger_expressions(chemin: Path) -> list[re.Pattern]:
    if not chemin.exists():
        return []
    motifs = []
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if ligne and not ligne.startswith("#"):
            motifs.append(re.compile(rf"(?<!\w){re.escape(ligne)}(?!\w)", re.IGNORECASE))
    return motifs


def _ligne(texte: str, position: int) -> int:
    return texte.count("\n", 0, position) + 1


def controler_texte(texte: str, rel: str, expressions: list[re.Pattern]) -> list[Probleme]:
    # Les blocs de code (journaux, commandes) ne sont pas analysés : on les neutralise
    # en conservant les sauts de ligne pour garder des numéros de ligne exacts.
    prose = BLOC_CODE.sub(lambda m: "\n" * m.group().count("\n"), texte)
    pbs = []
    for motif in expressions:
        for m in motif.finditer(prose):
            pbs.append(Probleme(AVERTISSEMENT, rel, f"formulation accusatrice « {m.group()} » ligne {_ligne(prose, m.start())} : "
                                                    "décrivez le mécanisme plutôt que la personne", NOM))
    for m in MENTION.finditer(prose):
        pbs.append(Probleme(AVERTISSEMENT, rel, f"mention de la personne @{m.group(1)} ligne {_ligne(prose, m.start())} : "
                                                "le récit doit rester anonyme", NOM))
    return pbs


def controler(fichiers: list[Path], contenu_dir: Path, racine: Path, config: dict) -> list[Probleme]:
    expressions = charger_expressions(racine / "scripts" / "expressions_accusatrices.txt")
    pbs: list[Probleme] = []
    for f in fichiers:
        try:
            parties = f.relative_to(contenu_dir).parts
        except ValueError:
            continue
        if len(parties) == 2 and parties[0] in TYPES.values() and f.suffix == ".md":
            texte = f.read_text(encoding="utf-8")
            # Le front matter (liste des témoins notamment) n'est pas un récit
            corps = texte.split("---", 2)[2] if texte.startswith("---") and texte.count("---") >= 2 else texte
            decalage = texte[: len(texte) - len(corps)].count("\n")
            for p in controler_texte(corps, f.relative_to(racine).as_posix(), expressions):
                pbs.append(Probleme(p.niveau, p.fichier, re.sub(r"ligne (\d+)", lambda m: f"ligne {int(m.group(1)) + decalage}", p.message), p.controle))
    return pbs

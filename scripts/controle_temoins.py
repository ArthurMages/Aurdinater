"""Pré-traitement n°6 : contrôle des témoignages « J'ai vécu ça ».

Compare chaque autopsie modifiée avec sa version sur la branche cible (git show)
pour vérifier qu'un témoignage n'ajoute que l'identifiant de l'auteur de la PR.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from contenus import TYPES, FRONT_MATTER, lire_front_matter
from rapport import ERREUR, Probleme

NOM = "temoins"


def version_de_base(rel: str, base: str, racine: Path) -> str | None:
    """Contenu du fichier sur la branche cible, ou None s'il n'y existait pas."""
    resultat = subprocess.run(["git", "show", f"{base}:{rel}"], cwd=racine,
                              capture_output=True, text=True, encoding="utf-8")
    return resultat.stdout if resultat.returncode == 0 else None


def comparer(avant: str, apres: str, rel: str, auteur_pr: str) -> tuple[list[Probleme], bool]:
    """Renvoie (problèmes, est_un_temoignage_pur)."""
    meta_avant, meta_apres = lire_front_matter(avant), lire_front_matter(apres)
    t_avant = [str(t) for t in (meta_avant.get("temoins") or [])]
    t_apres = [str(t) for t in (meta_apres.get("temoins") or [])]
    if t_avant == t_apres:
        return [], False

    ajoutes = [t for t in t_apres if t not in t_avant]
    retires = [t for t in t_avant if t not in t_apres]
    pbs = []
    if retires:
        pbs.append(Probleme(ERREUR, rel, f"témoin(s) retiré(s) : {', '.join(retires)} (seul un conservateur peut le faire)", NOM))
    if len(ajoutes) > 1:
        pbs.append(Probleme(ERREUR, rel, "un témoignage n'ajoute qu'un seul identifiant", NOM))
    if any(t.lower() != auteur_pr.lower() for t in ajoutes):
        pbs.append(Probleme(ERREUR, rel, f"vous ne pouvez ajouter que votre propre identifiant ({auteur_pr}), "
                                         f"pas {', '.join(t for t in ajoutes if t.lower() != auteur_pr.lower())}", NOM))

    # Témoignage « pur » : rien d'autre ne change que la liste des témoins
    corps_avant = FRONT_MATTER.match(avant).group(2) if FRONT_MATTER.match(avant) else avant
    corps_apres = FRONT_MATTER.match(apres).group(2) if FRONT_MATTER.match(apres) else apres
    autres_avant = {k: v for k, v in meta_avant.items() if k != "temoins"}
    autres_apres = {k: v for k, v in meta_apres.items() if k != "temoins"}
    pur = autres_avant == autres_apres and corps_avant.strip() == corps_apres.strip()
    return pbs, pur


def controler(fichiers: list[Path], contenu_dir: Path, racine: Path, base: str, auteur_pr: str) -> tuple[list[Probleme], bool]:
    """Renvoie (problèmes, la PR est-elle uniquement un témoignage ?)."""
    pbs: list[Probleme] = []
    temoignages_purs = []
    dossier_autopsies = (contenu_dir / TYPES["autopsie"]).resolve()
    for f in fichiers:
        if f.parent.resolve() != dossier_autopsies or f.suffix != ".md" or not f.is_file():
            continue
        rel = f.relative_to(racine).as_posix()
        avant = version_de_base(rel, base, racine)
        if avant is None:
            continue  # nouvelle autopsie : pas un témoignage
        p, pur = comparer(avant, f.read_text(encoding="utf-8"), rel, auteur_pr)
        pbs.extend(p)
        temoignages_purs.append(pur)
    est_temoignage = bool(temoignages_purs) and all(temoignages_purs) and len(fichiers) == 1
    return pbs, est_temoignage

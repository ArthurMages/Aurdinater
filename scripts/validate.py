"""Valide les contributions du musée Aurdinater (pré-traitements automatiques).

Usage :
    python scripts/validate.py                              # valide tout content/
    python scripts/validate.py content/enquetes/x.md        # valide uniquement ces fichiers
    python scripts/validate.py --rapport rapport.md ...     # écrit aussi un rapport Markdown
    python scripts/validate.py --perimetre ...              # PR d'un contributeur externe
    python scripts/validate.py --base origin/main --auteur-pr login ...   # contrôle des témoignages
    python scripts/validate.py --labels labels.txt ...      # labels à poser sur la PR

Code de sortie : 0 si aucune erreur bloquante, 1 sinon.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controle_blameless  # noqa: E402
import controle_format  # noqa: E402
import controle_qualite  # noqa: E402
import controle_securite  # noqa: E402
import controle_temoins  # noqa: E402
from contenus import RACINE, TYPES, charger_config, sortie_utf8  # noqa: E402
from rapport import ERREUR, rapport_markdown  # noqa: E402

CONTROLES = [controle_format, controle_securite, controle_blameless, controle_qualite]


def tous_les_fichiers(contenu_dir: Path) -> list[Path]:
    return sorted(f for f in contenu_dir.rglob("*") if f.is_file() and f.name != ".gitkeep")


def valider(fichiers: list[Path], contenu_dir: Path, racine: Path = RACINE, modifies: list[Path] | None = None):
    """Applique les contrôles aux fichiers existants ; `modifies` (y compris supprimés) active le périmètre."""
    config = charger_config(racine)
    problemes = []
    if modifies is not None:
        problemes.extend(controle_securite.controler_perimetre(modifies, contenu_dir, racine))
    for controle in CONTROLES:
        problemes.extend(controle.controler(fichiers, contenu_dir, racine, config))
    return problemes


def labels_pr(modifies: list[Path], contenu_dir: Path, est_temoignage: bool) -> list[str]:
    """Labels décrivant la PR, posés par le workflow rapport-pr.yml."""
    if est_temoignage:
        return ["temoignage"]
    labels = [type_ for type_, dossier in TYPES.items()
              if any(f.parent == (contenu_dir / dossier).resolve() for f in modifies)]
    if any(not f.is_relative_to(contenu_dir) for f in modifies):
        labels.append("site")
    return labels


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Valide les contributions du musée Aurdinater.")
    parser.add_argument("fichiers", nargs="*", type=Path, help="fichiers à valider (défaut : tout content/)")
    parser.add_argument("--contenu", type=Path, default=RACINE / "content")
    parser.add_argument("--rapport", type=Path, help="chemin du rapport Markdown à écrire")
    parser.add_argument("--perimetre", action="store_true",
                        help="contrôle aussi le périmètre (PR d'un contributeur externe)")
    parser.add_argument("--base", help="référence Git de la branche cible (ex. origin/main) pour les témoignages")
    parser.add_argument("--auteur-pr", help="identifiant GitHub de l'auteur de la PR")
    parser.add_argument("--labels", type=Path, help="fichier où écrire les labels de la PR (un par ligne)")
    args = parser.parse_args(argv)

    contenu_dir = args.contenu.resolve()
    if args.fichiers:
        modifies = [f.resolve() for f in args.fichiers]
        # Les fichiers supprimés n'ont pas de contenu à valider, mais comptent pour le périmètre
        fichiers = [f for f in modifies if f.is_file()]
    else:
        modifies = fichiers = tous_les_fichiers(contenu_dir)

    problemes = valider(fichiers, contenu_dir, modifies=modifies if args.perimetre else None)
    est_temoignage = False
    if args.base and args.auteur_pr:
        pbs, est_temoignage = controle_temoins.controler(fichiers, contenu_dir, RACINE, args.base, args.auteur_pr)
        problemes.extend(pbs)

    for p in problemes:
        print(p)
    scores = {} if est_temoignage else controle_qualite.scores(fichiers, contenu_dir, RACINE)
    for nom, score in scores.items():
        print(f"ℹ score de qualité {nom} : {score}/100")
    noms = [f.relative_to(RACINE).as_posix() if f.is_relative_to(RACINE) else str(f) for f in modifies]
    if args.rapport:
        args.rapport.write_text(rapport_markdown(problemes, noms, scores, est_temoignage), encoding="utf-8")
    if args.labels:
        args.labels.write_text("\n".join(labels_pr(modifies, contenu_dir, est_temoignage)) + "\n", encoding="utf-8")

    erreurs = sum(p.niveau == ERREUR for p in problemes)
    print(f"\n{len(fichiers)} fichier(s) analysé(s) : {erreurs} erreur(s), {len(problemes) - erreurs} avertissement(s)."
          + (" Témoignage « J'ai vécu ça » détecté." if est_temoignage else ""))
    return 1 if erreurs else 0


if __name__ == "__main__":
    sortie_utf8()
    sys.exit(main())

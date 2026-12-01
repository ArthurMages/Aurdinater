"""Valide les contributions d'Aurdinater (pré-traitements automatiques).

Usage :
    python scripts/validate.py                      # valide tout content/
    python scripts/validate.py content/fiches/x.md  # valide uniquement ces fichiers
    python scripts/validate.py --rapport rapport.md # écrit aussi un rapport Markdown

Code de sortie : 0 si aucune erreur bloquante, 1 sinon.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controle_format  # noqa: E402
from contenus import RACINE, charger_config  # noqa: E402
from rapport import ERREUR, rapport_markdown  # noqa: E402

CONTROLES = [controle_format]


def tous_les_fichiers(contenu_dir: Path) -> list[Path]:
    return sorted(f for f in contenu_dir.rglob("*") if f.is_file() and f.name != ".gitkeep")


def valider(fichiers: list[Path], contenu_dir: Path, racine: Path = RACINE):
    config = charger_config(racine)
    problemes = []
    for controle in CONTROLES:
        problemes.extend(controle.controler(fichiers, contenu_dir, racine, config))
    return problemes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Valide les contributions d'Aurdinater.")
    parser.add_argument("fichiers", nargs="*", type=Path, help="fichiers à valider (défaut : tout content/)")
    parser.add_argument("--contenu", type=Path, default=RACINE / "content")
    parser.add_argument("--rapport", type=Path, help="chemin du rapport Markdown à écrire")
    args = parser.parse_args(argv)

    contenu_dir = args.contenu.resolve()
    if args.fichiers:
        # Les fichiers supprimés par la contribution n'ont pas à être validés
        fichiers = [f.resolve() for f in args.fichiers if f.exists()]
    else:
        fichiers = tous_les_fichiers(contenu_dir)

    problemes = valider(fichiers, contenu_dir)
    for p in problemes:
        print(p)
    noms = [f.relative_to(RACINE).as_posix() if f.is_relative_to(RACINE) else str(f) for f in fichiers]
    if args.rapport:
        args.rapport.write_text(rapport_markdown(problemes, noms), encoding="utf-8")

    erreurs = sum(p.niveau == ERREUR for p in problemes)
    print(f"\n{len(fichiers)} fichier(s) analysé(s) : {erreurs} erreur(s), {len(problemes) - erreurs} avertissement(s).")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())

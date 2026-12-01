"""Valide les contributions d'Aurdinater (pré-traitements automatiques).

Usage :
    python scripts/validate.py                      # valide tout content/
    python scripts/validate.py content/fiches/x.md  # valide uniquement ces fichiers
    python scripts/validate.py --rapport rapport.md # écrit aussi un rapport Markdown
    python scripts/validate.py --perimetre <fichiers modifiés par une PR externe>

Code de sortie : 0 si aucune erreur bloquante, 1 sinon.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controle_format  # noqa: E402
import controle_qualite  # noqa: E402
import controle_securite  # noqa: E402
from contenus import RACINE, charger_config  # noqa: E402
from rapport import ERREUR, rapport_markdown  # noqa: E402

CONTROLES = [controle_format, controle_securite, controle_qualite]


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Valide les contributions d'Aurdinater.")
    parser.add_argument("fichiers", nargs="*", type=Path, help="fichiers à valider (défaut : tout content/)")
    parser.add_argument("--contenu", type=Path, default=RACINE / "content")
    parser.add_argument("--rapport", type=Path, help="chemin du rapport Markdown à écrire")
    parser.add_argument("--perimetre", action="store_true",
                        help="contrôle aussi le périmètre (PR d'un contributeur externe)")
    args = parser.parse_args(argv)

    contenu_dir = args.contenu.resolve()
    if args.fichiers:
        modifies = [f.resolve() for f in args.fichiers]
        # Les fichiers supprimés n'ont pas de contenu à valider, mais comptent pour le périmètre
        fichiers = [f for f in modifies if f.is_file()]
    else:
        modifies = fichiers = tous_les_fichiers(contenu_dir)

    problemes = valider(fichiers, contenu_dir, modifies=modifies if args.perimetre else None)
    for p in problemes:
        print(p)
    noms = [f.relative_to(RACINE).as_posix() if f.is_relative_to(RACINE) else str(f) for f in fichiers]
    scores = controle_qualite.scores(fichiers, contenu_dir, RACINE)
    for nom, score in scores.items():
        print(f"ℹ score de qualité {nom} : {score}/100")
    if args.rapport:
        args.rapport.write_text(rapport_markdown(problemes, noms, scores), encoding="utf-8")

    erreurs = sum(p.niveau == ERREUR for p in problemes)
    print(f"\n{len(fichiers)} fichier(s) analysé(s) : {erreurs} erreur(s), {len(problemes) - erreurs} avertissement(s).")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())

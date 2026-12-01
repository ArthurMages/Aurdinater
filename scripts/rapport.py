"""Structures communes aux contrôles de contributions et rendu du rapport."""
from __future__ import annotations

from dataclasses import dataclass

ERREUR = "erreur"
AVERTISSEMENT = "avertissement"


@dataclass(frozen=True)
class Probleme:
    niveau: str        # ERREUR (bloquant) ou AVERTISSEMENT (informatif)
    fichier: str       # chemin relatif au dépôt
    message: str
    controle: str      # nom du contrôle à l'origine du problème

    def __str__(self) -> str:
        icone = "✖" if self.niveau == ERREUR else "⚠"
        return f"{icone} [{self.controle}] {self.fichier} : {self.message}"


def rapport_markdown(problemes: list[Probleme], fichiers: list[str], scores: dict[str, int] | None = None,
                     temoignage: bool = False) -> str:
    erreurs = [p for p in problemes if p.niveau == ERREUR]
    avertissements = [p for p in problemes if p.niveau == AVERTISSEMENT]
    lignes = ["## Rapport de validation Aurdinater", ""]
    if temoignage:
        lignes += ["🙋 **Témoignage « J'ai vécu ça »** : seule la liste des témoins d'une autopsie est modifiée.", ""]
    if erreurs:
        lignes.append(f"❌ **{len(erreurs)} erreur(s) bloquante(s)**, {len(avertissements)} avertissement(s).")
    else:
        lignes.append(f"✅ **Contribution conforme** ({len(avertissements)} avertissement(s)).")
    lignes += ["", f"Fichiers analysés : {len(fichiers)}", ""]

    if scores:
        lignes += ["### Score de qualité indicatif", "", "| Contenu | Score |", "|---|---|"]
        lignes += [f"| `{f}` | {s}/100 |" for f, s in scores.items()]
        lignes.append("")

    for titre, liste in (("Erreurs", erreurs), ("Avertissements", avertissements)):
        if liste:
            lignes += [f"### {titre}", "", "| Contrôle | Fichier | Détail |", "|---|---|---|"]
            lignes += [f"| {p.controle} | `{p.fichier}` | {p.message} |" for p in liste]
            lignes.append("")

    lignes.append("_Le format attendu est décrit dans [CONTRIBUTING.md](../blob/main/CONTRIBUTING.md)._")
    return "\n".join(lignes) + "\n"

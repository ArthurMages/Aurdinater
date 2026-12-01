"""Convertit une issue « Proposer un article » en fichiers de contenu (processus 3).

Variables d'environnement : ISSUE_BODY, ISSUE_AUTHOR, ISSUE_NUMBER.
Écrit le contenu (et la fiche auteur si besoin) puis, si GITHUB_OUTPUT est défini,
expose `fichiers`, `titre` et `branche` aux étapes suivantes du workflow.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contenus import RACINE, TYPES  # noqa: E402

CHAMPS = {
    "Titre": "titre",
    "Type de contenu": "type",
    "Catégorie": "categorie",
    "Tags (séparés par des virgules, 5 maximum)": "tags",
    "Résumé": "resume",
    "Contenu (Markdown)": "contenu",
}
SANS_REPONSE = "_No response_"


class PropositionInvalide(Exception):
    pass


def analyser_formulaire(corps: str) -> dict[str, str]:
    """Découpe le corps d'une issue de formulaire GitHub (sections « ### Libellé »)."""
    morceaux = re.split(r"^###[ \t]+(.+?)[ \t]*$", corps.replace("\r\n", "\n"), flags=re.MULTILINE)
    valeurs = {}
    for libelle, valeur in zip(morceaux[1::2], morceaux[2::2]):
        if libelle in CHAMPS:
            valeur = valeur.strip()
            valeurs[CHAMPS[libelle]] = "" if valeur == SANS_REPONSE else valeur
    return valeurs


def retirer_bloc_markdown(texte: str) -> str:
    """Le champ « render: markdown » est entouré d'un bloc ```markdown par GitHub."""
    m = re.fullmatch(r"```(?:markdown|md)?\n(.*)\n```", texte.strip(), flags=re.DOTALL)
    return m.group(1) if m else texte


def slugifier(texte: str, longueur_max: int = 60) -> str:
    ascii_ = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")
    return slug[:longueur_max].rstrip("-") or "proposition"


def construire_fichiers(valeurs: dict[str, str], auteur: str, date: dt.date) -> dict[str, str]:
    """Renvoie {chemin relatif: contenu} des fichiers à créer."""
    for champ in ("titre", "type", "categorie", "resume", "contenu"):
        if not valeurs.get(champ):
            raise PropositionInvalide(f"champ « {champ} » vide dans la proposition")
    if valeurs["type"] not in TYPES:
        raise PropositionInvalide(f"type « {valeurs['type']} » inconnu")

    tags = [slugifier(t, 30) for t in valeurs.get("tags", "").split(",") if t.strip()]
    slug = slugifier(valeurs["titre"])
    nom = f"{date.isoformat()}-{slug}.md" if valeurs["type"] == "article" else f"{slug}.md"
    chemin = f"content/{TYPES[valeurs['type']]}/{nom}"

    # Chaînes JSON = chaînes YAML valides, échappées correctement
    entete = "\n".join([
        "---",
        f"title: {json.dumps(valeurs['titre'], ensure_ascii=False)}",
        f"type: {valeurs['type']}",
        f"author: {auteur}",
        f"date: {date.isoformat()}",
        f"category: {valeurs['categorie']}",
        f"tags: [{', '.join(tags)}]",
        f"summary: {json.dumps(valeurs['resume'], ensure_ascii=False)}",
        "---",
    ])
    fichiers = {chemin: f"{entete}\n\n{retirer_bloc_markdown(valeurs['contenu']).strip()}\n"}

    fiche_auteur = f"content/auteurs/{auteur}.yml"
    if not (RACINE / fiche_auteur).exists():
        fichiers[fiche_auteur] = (
            f"name: {auteur}\n"
            f"github: {auteur}\n"
            "bio: \"Contributeur ou contributrice Aurdinater.\"\n"
        )
    return fichiers


def main() -> int:
    corps = os.environ.get("ISSUE_BODY", "")
    auteur = os.environ["ISSUE_AUTHOR"]
    numero = os.environ["ISSUE_NUMBER"]
    try:
        fichiers = construire_fichiers(analyser_formulaire(corps), auteur, dt.date.today())
    except PropositionInvalide as exc:
        print(f"Proposition invalide : {exc}", file=sys.stderr)
        return 2

    for rel, texte in fichiers.items():
        chemin = RACINE / rel
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(texte, encoding="utf-8")
        print(f"Créé : {rel}")

    sortie = os.environ.get("GITHUB_OUTPUT")
    if sortie:
        titre = analyser_formulaire(corps)["titre"].replace("\n", " ")
        with open(sortie, "a", encoding="utf-8") as f:
            f.write(f"fichiers={' '.join(fichiers)}\n")
            f.write(f"titre={titre}\n")
            f.write(f"branche=contrib/issue-{numero}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

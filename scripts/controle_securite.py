"""Pré-traitements n°2, n°3 et n°7 : données sensibles, périmètre de la PR et contenu indésirable."""
from __future__ import annotations

import ipaddress
import re
from pathlib import Path

from contenus import TYPES
from rapport import AVERTISSEMENT, ERREUR, Probleme

NOM_SECRETS = "secrets"
NOM_FILTRAGE = "filtrage"
NOM_PERIMETRE = "perimetre"
NOM_IMAGES = "images"

MOTIFS_SECRETS = {
    "clé privée": re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY"),
    "clé d'accès AWS": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "jeton GitHub": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}"),
    "jeton Slack": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    "clé d'API Google": re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    "jeton JWT": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    "mot de passe en clair": re.compile(
        r"(?i)\b(?:password|passwd|pwd|mot_de_passe|secret)\s*[:=]\s*['\"]?"
        r"(?!<|\$|\{|\*{3}|x{3}|changeme|motdepasse|example|exemple)[^\s'\"<>]{6,}"),
}
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
RESEAUX_PRIVES = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
DOMAINES_EMAIL_AUTORISES = {"example.com", "example.org", "example.net", "exemple.fr", "users.noreply.github.com"}

LIEN = re.compile(r"https?://([^/\s)\]>\"']+)[^\s)\]>\"']*", re.IGNORECASE)
RACCOURCISSEURS = {"bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "buff.ly", "cutt.ly", "shorturl.at", "rebrand.ly"}
AFFILIATION = re.compile(r"[?&](?:ref|aff|affiliate|affid|tag|utm_[a-z]+)=", re.IGNORECASE)
LIENS_MAX = 15

EXTENSIONS_IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
TAILLE_IMAGE_MAX = 500 * 1024


def charger_mots_interdits(chemin: Path) -> list[re.Pattern]:
    if not chemin.exists():
        return []
    motifs = []
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if ligne and not ligne.startswith("#"):
            motifs.append(re.compile(rf"(?<!\w){re.escape(ligne)}(?!\w)", re.IGNORECASE))
    return motifs


def _numero_ligne(texte: str, position: int) -> int:
    return texte.count("\n", 0, position) + 1


def controler_secrets(texte: str, rel: str) -> list[Probleme]:
    pbs = []
    for nom, motif in MOTIFS_SECRETS.items():
        for m in motif.finditer(texte):
            pbs.append(Probleme(ERREUR, rel, f"{nom} détecté(e) ligne {_numero_ligne(texte, m.start())}", NOM_SECRETS))
    for m in IPV4.finditer(texte):
        try:
            ip = ipaddress.ip_address(m.group())
        except ValueError:
            continue
        if any(ip in reseau for reseau in RESEAUX_PRIVES):
            pbs.append(Probleme(ERREUR, rel, f"adresse IP interne {ip} ligne {_numero_ligne(texte, m.start())} "
                                             "(utilisez la plage de documentation 192.0.2.0/24)", NOM_SECRETS))
    for m in EMAIL.finditer(texte):
        if m.group(1).lower() not in DOMAINES_EMAIL_AUTORISES:
            pbs.append(Probleme(AVERTISSEMENT, rel, f"adresse e-mail {m.group()} ligne {_numero_ligne(texte, m.start())} : "
                                                    "est-elle publique ?", NOM_SECRETS))
    return pbs


def controler_filtrage(texte: str, rel: str, mots_interdits: list[re.Pattern]) -> list[Probleme]:
    pbs = []
    for motif in mots_interdits:
        if m := motif.search(texte):
            pbs.append(Probleme(ERREUR, rel, f"terme interdit « {m.group()} » ligne {_numero_ligne(texte, m.start())}", NOM_FILTRAGE))
    liens = list(LIEN.finditer(texte))
    for m in liens:
        domaine = m.group(1).lower().removeprefix("www.")
        if domaine in RACCOURCISSEURS:
            pbs.append(Probleme(ERREUR, rel, f"lien raccourci interdit ({m.group()}) : utilisez l'URL complète", NOM_FILTRAGE))
        elif AFFILIATION.search(m.group()):
            pbs.append(Probleme(AVERTISSEMENT, rel, f"lien avec paramètre de suivi ou d'affiliation ({m.group()})", NOM_FILTRAGE))
    if len(liens) > LIENS_MAX:
        pbs.append(Probleme(AVERTISSEMENT, rel, f"{len(liens)} liens externes (plus de {LIENS_MAX}) : contenu promotionnel ?", NOM_FILTRAGE))
    return pbs


def controler_image(chemin: Path, rel: str) -> list[Probleme]:
    pbs = []
    if chemin.suffix.lower() not in EXTENSIONS_IMAGES:
        pbs.append(Probleme(ERREUR, rel, f"format d'image non autorisé ({', '.join(sorted(EXTENSIONS_IMAGES))})", NOM_IMAGES))
    taille = chemin.stat().st_size
    if taille > TAILLE_IMAGE_MAX:
        pbs.append(Probleme(ERREUR, rel, f"image trop lourde ({taille // 1024} Ko > {TAILLE_IMAGE_MAX // 1024} Ko)", NOM_IMAGES))
    if chemin.suffix.lower() == ".svg" and re.search(rb"<script|\bon\w+\s*=", chemin.read_bytes(), re.IGNORECASE):
        pbs.append(Probleme(ERREUR, rel, "SVG contenant du script : interdit", NOM_IMAGES))
    return pbs


def controler_perimetre(fichiers: list[Path], contenu_dir: Path, racine: Path) -> list[Probleme]:
    """Une PR de contributeur externe ne touche que content/ et n'apporte qu'un seul contenu."""
    pbs = []
    contenus = []
    for f in fichiers:
        rel = f.relative_to(racine).as_posix()
        try:
            parties = f.relative_to(contenu_dir).parts
        except ValueError:
            pbs.append(Probleme(ERREUR, rel, "un contributeur ne peut modifier que des fichiers sous content/", NOM_PERIMETRE))
            continue
        if len(parties) == 2 and parties[0] in TYPES.values():
            contenus.append(rel)
    if len(contenus) > 1:
        pbs.append(Probleme(ERREUR, ", ".join(contenus), "un seul contenu par pull request", NOM_PERIMETRE))
    return pbs


def controler(fichiers: list[Path], contenu_dir: Path, racine: Path, config: dict) -> list[Probleme]:
    mots_interdits = charger_mots_interdits(racine / "scripts" / "mots_interdits.txt")
    pbs: list[Probleme] = []
    for f in fichiers:
        rel = f.relative_to(racine).as_posix()
        try:
            parties = f.relative_to(contenu_dir).parts
        except ValueError:
            continue
        if parties[0] == "images":
            pbs.extend(controler_image(f, rel))
        elif f.suffix in (".md", ".yml"):
            texte = f.read_text(encoding="utf-8", errors="replace")
            pbs.extend(controler_secrets(texte, rel))
            pbs.extend(controler_filtrage(texte, rel, mots_interdits))
    return pbs

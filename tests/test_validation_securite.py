from pathlib import Path

import controle_securite as sec
from rapport import AVERTISSEMENT, ERREUR

MOTS = sec.charger_mots_interdits(Path(__file__).resolve().parent.parent / "scripts" / "mots_interdits.txt")


def niveaux(pbs):
    return [p.niveau for p in pbs]


def test_texte_sain():
    texte = "Configurez Prometheus sur 192.0.2.10:9100 et consultez https://prometheus.io/docs/."
    assert sec.controler_secrets(texte, "a.md") == []
    assert sec.controler_filtrage(texte, "a.md", MOTS) == []


def test_cle_privee():
    pbs = sec.controler_secrets("-----BEGIN OPENSSH PRIVATE KEY-----\nabc", "a.md")
    assert niveaux(pbs) == [ERREUR] and "clé privée" in pbs[0].message


def test_cle_aws():
    assert sec.controler_secrets("aws_access_key_id = AKIAIOSFODNN7EXAMPLE", "a.md")


def test_jeton_github():
    assert sec.controler_secrets("token: ghp_" + "a1B2" * 9, "a.md")


def test_mot_de_passe_en_clair_mais_pas_les_exemples():
    assert sec.controler_secrets("password: Sup3rS3cret!", "a.md")
    assert sec.controler_secrets("password: <VOTRE_MOT_DE_PASSE>", "a.md") == []
    assert sec.controler_secrets("password: ${DB_PASSWORD}", "a.md") == []


def test_ip_interne_avec_numero_de_ligne():
    pbs = sec.controler_secrets("ligne 1\nssh admin@192.168.1.20", "a.md")
    assert niveaux(pbs) == [ERREUR] and "ligne 2" in pbs[0].message


def test_ip_publique_ou_documentation_acceptee():
    assert sec.controler_secrets("8.8.8.8 et 203.0.113.5 et 127.0.0.1", "a.md") == []


def test_email_personnel_signale():
    pbs = sec.controler_secrets("contact : jean.dupont@entreprise.fr", "a.md")
    assert niveaux(pbs) == [AVERTISSEMENT]
    assert sec.controler_secrets("contact : admin@example.com", "a.md") == []


def test_terme_interdit():
    pbs = sec.controler_filtrage("Profitez de ce Code Promo exclusif", "a.md", MOTS)
    assert niveaux(pbs) == [ERREUR]


def test_terme_interdit_mot_entier_uniquement():
    assert sec.controler_filtrage("Le module casino_lib est un exemple", "a.md", MOTS) == []


def test_lien_raccourci():
    assert niveaux(sec.controler_filtrage("Voir https://bit.ly/abc", "a.md", MOTS)) == [ERREUR]


def test_lien_affiliation():
    assert niveaux(sec.controler_filtrage("https://boutique.fr/produit?ref=moi", "a.md", MOTS)) == [AVERTISSEMENT]


def test_trop_de_liens():
    texte = " ".join(f"https://site{i}.fr" for i in range(20))
    assert niveaux(sec.controler_filtrage(texte, "a.md", MOTS)) == [AVERTISSEMENT]


def test_images(tmp_path):
    lourde = tmp_path / "lourde.png"
    lourde.write_bytes(b"0" * (600 * 1024))
    assert "trop lourde" in sec.controler_image(lourde, "x")[0].message
    svg = tmp_path / "piege.svg"
    svg.write_text('<svg onload="alert(1)"></svg>', encoding="utf-8")
    assert "script" in sec.controler_image(svg, "x")[0].message
    exe = tmp_path / "virus.exe"
    exe.write_bytes(b"MZ")
    assert "format" in sec.controler_image(exe, "x")[0].message


def test_perimetre(tmp_path):
    racine = tmp_path
    contenu = racine / "content"
    fichiers = [contenu / "autopsies" / "2026-01-01-a.md", contenu / "enquetes" / "b.md",
                racine / ".github" / "workflows" / "deploy.yml"]
    pbs = sec.controler_perimetre(fichiers, contenu, racine)
    messages = " | ".join(p.message for p in pbs)
    assert "sous content/" in messages and "un seul contenu" in messages


def test_perimetre_contribution_simple(tmp_path):
    contenu = tmp_path / "content"
    fichiers = [contenu / "enquetes" / "b.md", contenu / "auteurs" / "moi.yml", contenu / "images" / "schema.png"]
    assert sec.controler_perimetre(fichiers, contenu, tmp_path) == []

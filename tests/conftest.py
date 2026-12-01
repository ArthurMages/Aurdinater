import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

ARTICLE = """---
title: "Un article de test"
type: article
author: testeur
date: 2026-12-01
category: linux
tags: [test, linux]
summary: "Résumé de l'article de test."
---

## Contexte

{corps}
"""

FICHE = """---
title: "Une fiche de test"
type: fiche
author: testeur
date: 2026-11-15
category: kubernetes
tags: [kubernetes]
summary: "Résumé de la fiche de test."
---

## Symptôme

{corps}
"""


@pytest.fixture
def contenu_dir(tmp_path: Path) -> Path:
    """Arborescence content/ minimale et valide."""
    racine = tmp_path / "content"
    (racine / "articles").mkdir(parents=True)
    (racine / "fiches").mkdir()
    (racine / "auteurs").mkdir()
    (racine / "auteurs" / "testeur.yml").write_text(
        "name: Testeur T.\ngithub: testeur\nbio: Compte de test.\n", encoding="utf-8")
    (racine / "articles" / "2026-12-01-article-de-test.md").write_text(
        ARTICLE.format(corps="Texte de démonstration " * 120), encoding="utf-8")
    (racine / "fiches" / "fiche-de-test.md").write_text(
        FICHE.format(corps="Commande de diagnostic " * 40), encoding="utf-8")
    return racine

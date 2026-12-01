import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))

AUTOPSIE = """---
title: "Une autopsie de test"
type: autopsie
author: testeur
date: 2026-12-01
cause: dns
severite: 2
duree: 90
tags: [test, dns]
summary: "Résumé de l'autopsie de test."
temoins: [temoin-un]
---

## Contexte

{corps}

## Chronologie

- **10:00** – détection
- **11:30** – résolution

## Cause racine

Un enregistrement DNS mal configuré.

## Actions correctives

1. Superviser la résolution.
"""

ENQUETE = """---
title: "Une enquête de test"
type: enquete
author: testeur
date: 2026-11-15
cause: dns
difficulte: 2
tags: [dns]
summary: "Résumé de l'enquête de test."
source: 2026-12-01-autopsie-de-test
---

## Le dossier

{corps}

## Indice 1 – Premier indice

```text
dig example.org
```

## Indice 2 – Second indice

Le TTL est très long.

## Solution

C'était le DNS.
"""


@pytest.fixture
def contenu_dir(tmp_path: Path) -> Path:
    """Arborescence content/ minimale et valide : une autopsie, une enquête tirée d'elle, un auteur."""
    racine = tmp_path / "content"
    (racine / "autopsies").mkdir(parents=True)
    (racine / "enquetes").mkdir()
    (racine / "auteurs").mkdir()
    (racine / "auteurs" / "testeur.yml").write_text(
        "name: Testeur T.\ngithub: testeur\nbio: Compte de test.\n", encoding="utf-8")
    (racine / "autopsies" / "2026-12-01-autopsie-de-test.md").write_text(
        AUTOPSIE.format(corps="Texte de démonstration " * 140), encoding="utf-8")
    (racine / "enquetes" / "enquete-de-test.md").write_text(
        ENQUETE.format(corps="Symptôme observé " * 70), encoding="utf-8")
    return racine

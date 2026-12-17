"""La sortie console des scripts ne doit pas dépendre de l'encodage du terminal (cp1252 sous Windows)."""
import os
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


def test_validate_supporte_une_console_cp1252():
    env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
    resultat = subprocess.run(
        [sys.executable, str(RACINE / "scripts" / "validate.py")],
        cwd=RACINE, env=env, capture_output=True,
    )
    assert b"UnicodeEncodeError" not in resultat.stderr
    assert resultat.returncode == 0

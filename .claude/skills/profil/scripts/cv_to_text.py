#!/usr/bin/env python3
"""Extrait le texte brut d'un CV vers stdout, pour alimenter le skill `profil`.

Usage :
    python cv_to_text.py <chemin_du_cv>

Formats pris en charge :
    - .pdf        -> pdfplumber (dépendance déjà présente dans Auto Emploi)
    - .txt / .md  -> lu tel quel

Autres formats (.docx, .doc, images) : convertir en PDF, ou coller directement
le texte du CV dans la conversation.
"""

import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python cv_to_text.py <chemin_du_cv>", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"Fichier introuvable : {path}", file=sys.stderr)
        return 1

    ext = path.suffix.lower()

    if ext in (".txt", ".md"):
        sys.stdout.write(path.read_text(encoding="utf-8", errors="replace"))
        return 0

    if ext == ".pdf":
        try:
            import pdfplumber
        except ImportError:
            print(
                "pdfplumber est requis (pip install pdfplumber), "
                "ou utilisez l'outil 'pdftotext'.",
                file=sys.stderr,
            )
            return 1
        with pdfplumber.open(str(path)) as pdf:
            for page in pdf.pages:
                sys.stdout.write((page.extract_text() or "") + "\n")
        return 0

    print(
        f"Format non pris en charge ({ext or 'inconnu'}). "
        "Convertir en PDF/TXT, ou coller le texte du CV.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Mots par langue d'un chapitre : python3 scripts/compte_mots_cours.py meteo-cotier"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cours_page as C

ident = sys.argv[1] if len(sys.argv) > 1 else "meteo-cotier"
for lang in C.LANGUES:
    print(lang, len(" ".join(C.TEXTES[lang]["ch"][ident]["p"]).split()))

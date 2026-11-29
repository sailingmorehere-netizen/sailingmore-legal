#!/usr/bin/env python3
"""Relais : la copie de travail n'embarque pas pavillons_cours.py ; la source unique reste
/opt/data/scripts/pavillons_cours.py (rien n'est dupliqué). Si le vrai module est présent à côté
de ce fichier dans l'arbre publié, ce relais ne doit pas être publié."""
import importlib.util
import sys
from pathlib import Path

_REEL = Path("/opt/data/cache/sauvegardes/claude/scripts/pavillons_cours.py")
_spec = importlib.util.spec_from_file_location("pavillons_cours", _REEL)
_mod = importlib.util.module_from_spec(_spec)
sys.modules["pavillons_cours"] = _mod
_spec.loader.exec_module(_mod)

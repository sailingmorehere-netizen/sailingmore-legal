#!/usr/bin/env python3
"""Relais : la source unique reste /opt/data/scripts/simulateur_exercice.py (absente de la copie).
Ce relais ne doit pas être publié."""
import importlib.util
import sys
from pathlib import Path

_REEL = Path("/opt/data/cache/sauvegardes/claude/scripts/simulateur_exercice.py")
_spec = importlib.util.spec_from_file_location("simulateur_exercice", _REEL)
_mod = importlib.util.module_from_spec(_spec)
sys.modules["simulateur_exercice"] = _mod
_spec.loader.exec_module(_mod)

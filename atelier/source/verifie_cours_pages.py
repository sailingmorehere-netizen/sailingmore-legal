#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Contrôle des pages du cours : délègue à verifie_cours56.py (h1, canonical, hreflang, JSON-LD, liens)."""
import os
import runpy

runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verifie_cours56.py'), run_name='__main__')

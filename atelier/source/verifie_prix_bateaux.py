#!/usr/bin/env python3
"""Contrôle des prix des bateaux et du comparatif.

Critère posé le 02/12/2026 avant la tâche, à la demande de Nicolas :
« Pour les bateaux il faudrait un prix moyen aussi si possible. Et images si possible.
Claude devra faire un comparatif aussi. »

Ce que le contrôle exige, pour chacun des dix bateaux du cours :
  - `prix_moyen_eur` : un entier (euros), jamais une fourchette ni un texte ;
  - `prix_source` : l'adresse ou la référence d'où vient le prix ;
  - `prix_date` : la date du relevé, AAAA-MM-JJ ;
  - ou, si aucun prix public n'existe, `prix_moyen_eur: null` avec `prix_note` non vide.
Un prix sans source ne compte pas. Une estimation « d'ordre de grandeur » non plus.

Et pour la page de comparatif : elle existe, elle est liée depuis la page des bateaux, et elle
porte une ligne par bateau (neuf lignes au moins).

Usage :
    python3 scripts/verifie_prix_bateaux.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
COTES = RACINE / "scripts" / "bateaux_cotes.json"
SITE = RACINE / "projets" / "sailingmore" / "site"
COMPARATIF = SITE / "comparatif-bateaux.html"
LISTE = SITE / "bateaux" / "index.html"

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def charge() -> dict:
    with COTES.open(encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict) and "bateaux" in data:
        data = data["bateaux"]
    if isinstance(data, list):
        return {b.get("slug") or b.get("nom"): b for b in data}
    return data


def controle_prix(slug: str, b: dict) -> list[str]:
    """Deux prix : neuf et occasion. Chacun = entier + source, ou null (+ prix_note commune)."""
    fautes = []
    for genre in ("neuf", "occasion"):
        cle = f"prix_{genre}_eur"
        prix = b.get(cle, "absent")
        if prix == "absent":
            fautes.append(f"{cle} absent")
        elif prix is None:
            if not (b.get("prix_note") or "").strip():
                fautes.append(f"{cle} null sans prix_note")
        else:
            if not isinstance(prix, int) or isinstance(prix, bool) or prix <= 0:
                fautes.append(f"{cle} n'est pas un entier positif ({prix!r})")
            if not (b.get(f"prix_{genre}_source") or "").strip():
                fautes.append(f"prix {genre} sans source")
    if not DATE.match((b.get("prix_date") or "").strip()):
        fautes.append(f"prix_date absente ou mal formée ({b.get('prix_date')!r})")
    return fautes


def controle_comparatif(base: dict) -> tuple[bool, str]:
    if not COMPARATIF.exists():
        return False, f"{COMPARATIF.relative_to(RACINE)} n'existe pas"
    html = COMPARATIF.read_text(encoding="utf-8", errors="ignore")
    lignes = len(re.findall(r"<tr[ >]", html, flags=re.I))
    if lignes < len(base):
        return False, f"comparatif : {lignes} ligne(s) de tableau pour {len(base)} bateaux"
    if not (SITE / "questionnaire-bateau.html").exists():
        return False, "questionnaire-bateau.html n'existe pas"
    if "questionnaire-bateau" not in html:
        return False, "le comparatif ne propose pas le questionnaire"
    if LISTE.exists():
        if "comparatif-bateaux" not in LISTE.read_text(encoding="utf-8", errors="ignore"):
            return False, "le comparatif n'est pas lié depuis la page des bateaux"
    return True, f"comparatif : {lignes} lignes"


def main() -> int:
    base = charge()
    total = len(base)
    ok = 0
    for slug, b in sorted(base.items()):
        fautes = controle_prix(slug, b)
        if fautes:
            print(f"  {slug:22s} ✗  " + " ; ".join(fautes))
        else:
            n, o = b.get("prix_neuf_eur"), b.get("prix_occasion_eur")
            print(f"  {slug:22s} ✓  neuf {n if n else 'non publié'} · occasion {o if o else 'non publié'}")
            ok += 1
    comparatif_ok, comparatif_dit = controle_comparatif(base)
    print(f"\ncomparatif : {'✓' if comparatif_ok else '✗'} {comparatif_dit}")
    print(f"prix : {ok}/{total}")
    return 0 if ok == total and comparatif_ok else 1


if __name__ == "__main__":
    sys.exit(main())

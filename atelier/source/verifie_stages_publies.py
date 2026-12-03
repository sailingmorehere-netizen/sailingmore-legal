#!/usr/bin/env python3
"""Le critère des stages : la page publiée doit contenir les offres neuves, sans perdre un lien.

Il sort en 0 quand les deux tiennent :
  · `cache/rhum/site/stages-proches.json` porte au moins `PLANCHER_OFFRES` offres (964 jusqu'au
    03/12/2026, abaissé après les retraits `hors_offre` : voir `claude/decisions-prises.md`) ;
  · `go-liens.json` garde toutes les adresses `go.php` qui étaient en ligne — aucune ne doit
    disparaître parce qu'on a reconstruit avec des modules de substitution.

Le nombre d'adresses attendu est gelé dans `projets/sailingmore/go-liens-attendu.json`, relevé sur
le direct le 01/12/2026 à 06 h 40 UTC (850 adresses). On ne le remonte pas : une adresse de plus est
permise, une adresse perdue est une régression.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

RACINE = Path(os.environ.get("SITE_ROOT", "/opt/data"))
SITE = Path(os.environ.get("SITE_PUBLIE", str(RACINE / "cache" / "rhum" / "site")))
ATTENDU = RACINE / "projets" / "sailingmore" / "go-liens-attendu.json"
# 03/12/2026, tâche 80 (autorisé par la consigne : 964 datait d'avant les retraits hors_offre). 881 offres
# publiées après la tâche ; la marge couvre les sessions qui passent (environ 34 en trente jours).
PLANCHER_OFFRES = 840
PLANCHER_LIENS = 850


def charger(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        print(f"illisible : {p} ({e})")
        return None


def main() -> int:
    fautes = []

    proches = charger(SITE / "stages-proches.json")
    if proches is None:
        fautes.append("stages-proches.json introuvable ou illisible")
    else:
        offres = proches.get("o") if isinstance(proches, dict) else proches
        n = len(offres or [])
        etat = "OK" if n >= PLANCHER_OFFRES else "MANQUE"
        print(f"stages-proches.json : {n} offres (plancher {PLANCHER_OFFRES}) — {etat}")
        if n < PLANCHER_OFFRES:
            fautes.append(f"{PLANCHER_OFFRES - n} offres manquantes")

    liens = charger(SITE / "go-liens.json")
    attendu = charger(ATTENDU)
    if liens is None:
        fautes.append("go-liens.json introuvable ou illisible")
    elif attendu is None:
        fautes.append(f"attendu introuvable : {ATTENDU}")
    else:
        perdus = sorted(set(attendu) - set(liens))
        print(f"go-liens.json : {len(liens)} adresses (plancher {PLANCHER_LIENS}, "
              f"{len(perdus)} perdue(s)) — {'OK' if not perdus else 'MANQUE'}")
        if len(liens) < PLANCHER_LIENS or perdus:
            fautes.append(f"{len(perdus)} adresse(s) go.php perdue(s) : {', '.join(perdus[:5])}")

    if fautes:
        print("NON : " + " ; ".join(fautes))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

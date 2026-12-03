#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 55 : marque `hors_offre` les 8 pages de liste UKSA de stages.json (idempotent).
Vérifiées le 03/12/2026 sur les copies du 25/11 (cache/debut53) : aucune n'affiche de prix, chacune
renvoie vers des fiches de cours. Réversible : retirer `hors_offre` et `hors_offre_motif`."""
import json
from pathlib import Path

F = Path(__file__).resolve().parents[1] / "projets/sailingmore/stages.json"
LIENS = {"https://uksa.org/courses/"} | {f"https://www.uksa.org/course/{s}/" for s in (
    "watersports", "safety", "engineering", "radio-communication", "leadership-management",
    "security", "dinghy-sailing")}
MOTIF = "page de liste UKSA, pas une offre (copie du 25/11/2026 : renvois vers des fiches, aucun prix)"

brut = F.read_text(encoding="utf-8")
d = json.loads(brut)
vus = [o for o in d["offres"] if o.get("ecole_slug") == "uksa" and o.get("lien") in LIENS]
assert len(vus) == 8, f"{len(vus)} entrées trouvées, 8 attendues"
for o in vus:
    o["hors_offre"] = True
    o["hors_offre_motif"] = MOTIF
# même mise en forme que le fichier lu
indent = next((len(l) - len(l.lstrip(" ")) for l in brut.split("\n")[1:2]), 0) or None
F.write_text(json.dumps(d, ensure_ascii=False, indent=indent) + ("\n" if brut.endswith("\n") else ""),
             encoding="utf-8")
print("8 entrées marquées, indent", indent)

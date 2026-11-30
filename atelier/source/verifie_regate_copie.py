#!/usr/bin/env python3
"""Compte les stages de régate (drapeau `regate`) : dans la base, publiables, et servis dans stages-proches.json.
Code 0 si au moins 80 offres publiables avec prix et lien ET 80 lignes servies. Tâche 25, 30/11/2026."""
import collections
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
import stages_page  # noqa: E402

d = json.loads((R / "projets/sailingmore/stages.json").read_text(encoding="utf-8"))
reg = [o for o in d["offres"] if o.get("regate")]
pub = [o for o in reg if stages_page.affichable(o) and not stages_page.non_stage(o.get("titre"), o.get("prix_eur"))
       and o.get("prix") is not None and o.get("lien")]
lignes = json.loads((R / "projets/sailingmore/site/stages-proches.json").read_text(encoding="utf-8"))["o"]
servies = [x for x in lignes if len(x) > 17 and x[17] and not x[16] and x[8] is not None and x[10]]
autres = [o for o in d["offres"] if not str(o.get("source", "")).startswith("tache 25")]
print(f"régate en base : {len(reg)} · publiables avec prix et lien : {len(pub)} · servies : {len(servies)}")
print(f"écoles : {len({o['ecole_slug'] for o in pub})} · liens distincts : {len({o['lien'] for o in pub})}")
print("pays d'école :", len({o['ecole_pays'] for o in pub}), dict(collections.Counter(o['ecole_pays'] for o in pub).most_common()))
print(f"offres antérieures à la tâche : {len(autres)} · lignes servies au total : {len(lignes)}")
sys.exit(0 if len(pub) >= 80 and len(servies) >= 80 else 1)

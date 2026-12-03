#!/usr/bin/env python3
"""Tâche 80 : lève `info` sur les offres que `info_stages_67.py` avait masquées faute de date et de prix,
et qui portent aujourd'hui une date de début ou un prix. Seules les entrées sans `hors_offre` ni `info_src`
sont touchées. Retour : sur les entrées `info_leve: "tache80"`, remettre `info: true`."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent.parent / "projets/sailingmore/stages.json"
brut = F.read_text(encoding="utf-8")
d = json.loads(brut)
n = 0
for o in d["offres"]:
    if (o.get("info") and not o.get("hors_offre") and not o.get("info_src")
            and (o.get("debut") or o.get("prix_eur") is not None)):
        del o["info"]
        o["info_leve"] = "tache80"
        n += 1
        print("-", o.get("ecole"), "|", o.get("titre"))
if n:
    F.with_name("stages.json.bak-avant-80").write_text(brut, encoding="utf-8")
    indent = len(brut.split("\n")[1]) - len(brut.split("\n")[1].lstrip())
    F.write_text(json.dumps(d, ensure_ascii=False, indent=indent or None)
                 + ("\n" if brut.endswith("\n") else ""), encoding="utf-8")
print("info levé :", n)

#!/usr/bin/env python3
"""Pose `niveau` sur les stages sans niveau dont le titre nomme un diplôme à niveau fixe.
Table explicite ; titre ambigu (deux niveaux différents) = rien. Usage : python3 scripts/niveau_depuis_titre.py [--ecrit]"""
import json, re, sys, unicodedata

TABLE = [  # (motif sur titre normalisé, niveau)
    (r"start yachting|competent crew|optimist|funboard.*initiation|initiation.*funboard", "debutant"),
    (r"day skipper|dayskipper", "intermediaire"),
    (r"coastal|yachtmaster|yacht master", "confirme"),
]

def norm(s):
    return unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()

def niveau_pour(titre):
    t = norm(titre)
    trouves = {n for p, n in TABLE if re.search(p, t)}
    return trouves.pop() if len(trouves) == 1 else None

def main():
    d = json.load(open("projets/sailingmore/stages.json", encoding="utf-8"))
    L = d["offres"]
    n = 0
    for x in L:
        if x.get("niveau"):
            continue
        titre = x.get("titre") or x.get("nom") or x.get("title") or ""
        v = niveau_pour(titre)
        if v:
            x["niveau"] = v
            n += 1
    print(f"{n} niveaux posés")
    if "--ecrit" in sys.argv:
        json.dump(d, open("projets/sailingmore/stages.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

main()

#!/usr/bin/env python3
"""La page des stages ne va pas se vider : sort 0 si au moins MIN offres de la base seront encore
affichables dans JOURS jours (règle `affichable` de scripts/stages_page.py : `verifie` de moins de
PEREMPTION_JOURS jours, session non terminée).

Usage : python3 verifie_stages_peremption.py [JOURS=45] [MIN=600]
        python3 verifie_stages_peremption.py liens URL [URL…]   # sort 0 si aucune offre affichée n'y mène
        python3 verifie_stages_peremption.py fraiches AAAA-MM-JJ MIN [ecole,ecole]  # offres relues depuis
"""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stages_page as s  # noqa: E402


def main():
    offres = s.charger()["offres"]
    if sys.argv[1:2] == ["liens"]:
        morts = [o for o in offres if s.affichable(o) and any(o.get("lien", "").startswith(u) for u in sys.argv[2:])]
        print(f"{len(morts)} offre(s) affichée(s) vers {sys.argv[2:]}")
        return 1 if morts or not sys.argv[2:] else 0
    if sys.argv[1:2] == ["fraiches"]:  # fraiches DEPUIS MIN [ecole,ecole…]
        depuis, mini = sys.argv[2], int(sys.argv[3])
        ecoles = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else None
        n = sum(s.affichable(o) and (o.get("verifie") or "") >= depuis
                and (ecoles is None or o.get("ecole_slug") in ecoles) for o in offres)
        print(f"{n} offres affichées relues depuis le {depuis} (minimum {mini})")
        return 0 if n >= mini else 1
    jours = int(sys.argv[1]) if len(sys.argv) > 1 else 45
    mini = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    quand = date.today() + timedelta(days=jours)
    n = sum(s.affichable(o, quand) for o in offres)
    print(f"{n} offres encore affichables le {quand} (minimum {mini})")
    return 0 if n >= mini else 1


sys.exit(main())

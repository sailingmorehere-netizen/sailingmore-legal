#!/usr/bin/env python3
"""Sort en 0 quand le trou d'une base est sous le seuil.

    python3 /opt/data/scripts/verifie_trou_base.py <base> <champ> <max_manque> [racine]

<base> : stages | regates | bourses (fichier projets/sailingmore/<base>.json).
Un champ « manque » s'il est absent, None ou "" (0 compte aussi, sauf pour lat/lon).
Racine par défaut : /opt/data.
"""
import json
import sys
from pathlib import Path


def lignes(d):
    if isinstance(d, list):
        return d
    for cle in ("offres", "regates", "bourses", "entrees"):
        if isinstance(d.get(cle), list):
            return d[cle]
    return next(v for v in d.values() if isinstance(v, list) and len(v) > 5)


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    base, champ, seuil = sys.argv[1], sys.argv[2], int(sys.argv[3])
    racine = Path(sys.argv[4] if len(sys.argv) > 4 else "/opt/data")
    d = json.loads((racine / "projets/sailingmore" / f"{base}.json").read_text(encoding="utf-8"))
    L = lignes(d)
    nombre = champ in ("lat", "lon")
    manque = sum(1 for o in L if o.get(champ) in (None, "") or (not nombre and o.get(champ) == 0))
    print(f"{base}.{champ} : manque {manque}/{len(L)} (seuil {seuil})")
    return 0 if manque <= seuil else 1


if __name__ == "__main__":
    sys.exit(main())

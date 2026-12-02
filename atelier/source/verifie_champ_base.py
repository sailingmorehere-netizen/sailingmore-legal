#!/usr/bin/env python3
"""Sort en 0 si le nombre de valeurs manquantes d'un champ d'une base du site est <= seuil.
Usage : verifie_champ_base.py <base.json> <champ> <max_manquant>
0 / 0.0 comptent comme remplis (lat=0.0 = equateur) ; '' / None / [] comptent comme vides."""
import json, os, sys

base, champ, seuil = sys.argv[1], sys.argv[2], int(sys.argv[3])
for racine in ("/opt/data/projets/sailingmore", "projets/sailingmore"):
    p = os.path.join(racine, base)
    if os.path.exists(p):
        break
else:
    sys.exit("base introuvable : " + base)
d = json.load(open(p, encoding="utf-8"))
if isinstance(d, dict):
    d = max((v for v in d.values() if isinstance(v, list)), key=len)
vide = lambda v: v is None or v == "" or v == []
manque = sum(1 for e in d if vide(e.get(champ)))
print(f"{base} {champ}: {manque}/{len(d)} manquants (seuil {seuil})")
sys.exit(0 if manque <= seuil else 1)

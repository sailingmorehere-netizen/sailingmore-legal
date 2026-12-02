#!/usr/bin/env python3
"""Sort 0 si le champ est vide sur au plus MAX % des entrées de la base.
Usage : verifie_champ_base.py <base.json> <champ> <max_pct> [--hors-info]
--hors-info : ignore les entrées sans debut, fin, duree_jours ni prix_eur (pages d'information)."""
import json, os, sys

def charge(nom):
    for r in ('/opt/data/projets/sailingmore', 'projets/sailingmore', '.'):
        p = os.path.join(r, nom)
        if os.path.exists(p):
            return json.load(open(p, encoding='utf-8'))
    sys.exit('base introuvable : ' + nom)

def liste(d):
    if isinstance(d, list):
        return d
    return max((v for v in d.values() if isinstance(v, list)), key=len)

def main():
    nom, champ, mx = sys.argv[1], sys.argv[2], float(sys.argv[3])
    L = liste(charge(nom))
    vide = lambda v: v in (None, '', [])
    if '--hors-info' in sys.argv:
        L = [e for e in L if not all(vide(e.get(c)) for c in ('debut', 'fin', 'duree_jours', 'prix_eur'))]
    n = sum(vide(e.get(champ)) for e in L)
    pct = 100 * n / max(1, len(L))
    print(f'{nom} {champ}: {n}/{len(L)} vides ({pct:.1f} %), seuil {mx} %')
    sys.exit(0 if pct <= mx else 1)

main()

#!/usr/bin/env python3
"""Compte, dans la copie seule, les bourses sans lat/lon (lecture seule)."""
import json

L = json.load(open('projets/sailingmore/bourses.json', encoding='utf-8'))
for k in ('lat', 'lon'):
    vides = [e['groupe'] for e in L if e.get(k) in (None, '', [])]
    print(f'copie {k}: {len(vides)} vides sur {len(L)} {vides}')
for e in L:
    if e['groupe'] == 'Virtual Regatta Inshore':
        print({k: e.get(k) for k in ('ou', 'lat', 'lon', 'x', 'y', 'methode')})
        print('depuis x,y :', round(90 - e['y'] * 1.8, 4), round(e['x'] * 3.6 - 180, 4))

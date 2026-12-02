#!/usr/bin/env python3
"""duree_jours = fin - debut + 1, seulement si debut et fin sont tous deux des dates ISO
explicites et que la durée est de 1 à 30 jours. Usage : [--ecrire]"""
import json, os, sys, datetime, collections
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'stages.json')
d = json.load(open(P, encoding='utf-8'))
n = 0
par = collections.Counter()
for e in d['offres']:
    if e.get('duree_jours') not in (None, '', []):
        continue
    try:
        a = datetime.date.fromisoformat(e.get('debut') or '')
        b = datetime.date.fromisoformat(e.get('fin') or '')
    except ValueError:
        continue
    k = (b - a).days + 1
    if 1 <= k <= 30:
        n += 1
        par[e['ecole']] += 1
        if '--ecrire' in sys.argv:
            e['duree_jours'] = k
            e['duree_src'] = 'dates'
print('derivables:', n, par.most_common(8))
if '--ecrire' in sys.argv:
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

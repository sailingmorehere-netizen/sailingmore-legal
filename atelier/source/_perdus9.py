#!/usr/bin/env python3
"""Tâche 9 : le meilleur relevé était 535 sans debut ; compare les sauvegardes pour voir si des dates ont disparu."""
import json, glob, os, time
def lit(p):
    d = json.load(open(p, encoding='utf-8'))
    return d['offres'] if isinstance(d, dict) else d
cur = lit('projets/sailingmore/stages.json')
K = lambda e: (e.get('lien'), e.get('titre'))
now = {K(e): e for e in cur}
F = glob.glob('projets/sailingmore/stages*.json*') + glob.glob('projets/sailingmore/*/stages*.json*') + glob.glob('/opt/data/projets/sailingmore/stages.json*')
for p in sorted(F, key=os.path.getmtime)[-25:]:
    try:
        L = lit(p)
        perdus = [e for e in L if e.get('debut') and K(e) in now and not now[K(e)].get('debut')]
        print(time.strftime('%d/%m %H:%M', time.localtime(os.path.getmtime(p))), p, len(L), 'sans debut', sum(not e.get('debut') for e in L), '| datées là, vides ici', len(perdus))
    except Exception as x:
        print(p, 'ERR', str(x)[:80])

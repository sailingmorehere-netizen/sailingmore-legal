"""Tâche 78 : pose la ligne de base de la charte (cliquet) après application des jetons.
Couleurs présentes dans >= 100 pages -> 'illustration_commune' (composants partagés de l'en-tête/pied) ;
le reste, page par page, dans 'illustration' ; ombres et largeurs mesurées ajoutées aux tolérances."""
import os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetons_charte as jc, controle_charte as c
j = jc.charge()
noyau = {v['v'].lower() for v in j['couleurs'].values()}
mes = {}
nb = collections.Counter()
for p in jc.pages():
    n = os.path.basename(p)
    r = c.mesure_page(open(p, encoding='utf-8').read(), j)
    mes[n] = r
    for x in r['illus']: nb[x] += 1
commune = sorted(x for x, k in nb.items() if k >= 100 and x not in noyau)
j['illustration_commune'] = commune
om = set(j['ombres_tolerees']); lg = set(j['largeurs_toleres'])
for n, r in mes.items():
    d = j['illustration'].setdefault(n, {})
    for x, k in r['illus'].items():
        if x not in commune and x not in d: d[x] = k
    for o in r['ombres']: om.add(o)
    for w in r['largeurs']: lg.add(w)
j['illustration'] = {k: v for k, v in j['illustration'].items() if v}
j['ombres_tolerees'] = sorted(om)
j['largeurs_toleres'] = list(j['largeurs_toleres']) + sorted(lg - set(j['largeurs_toleres']))
with open(jc.JETONS, 'w', encoding='utf-8') as f:
    json.dump(j, f, ensure_ascii=False, indent=2); f.write('\n')
print(len(commune), 'communes;', len(j['illustration']), 'pages avec liste;', len(om), 'ombres;', len(j['largeurs_toleres']), 'largeurs')

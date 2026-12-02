import os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetons_charte as jc, controle_charte as c
j = jc.charge()
ombres = set(j['ombres_tolerees']); larg = set(j['largeurs_toleres']); bloc = jc.bloc(j)
cnt = collections.Counter(); pg = {}
for p in jc.pages():
    n = os.path.basename(p); t = open(p, encoding='utf-8').read(); r = c.mesure_page(t, j)
    ok = set(j['illustration'].get(n, {})); k = []
    if bloc not in t: k.append('bloc')
    k += ['couleur'] * sum(1 for x in r['illus'] if x not in ok)
    k += ['famille'] * sum(1 for f in r['familles'] if not f.startswith(('var(--police', 'var(--mono', 'var(--livre', 'inherit')))
    k += ['petite'] * len(r['petites'])
    k += ['rayon'] * sum(1 for x in r['rayons'] if x not in c.RAYONS_OK and not x.startswith('var(--r-'))
    k += ['ombre'] * sum(1 for o in r['ombres'] if o not in ombres)
    k += ['largeur'] * sum(1 for w in r['largeurs'] if w not in larg)
    if not re.search(r'name=["\']viewport', t): k.append('viewport')
    for x in k: cnt[x] += 1
    if k: pg[n] = collections.Counter(k)
print(dict(cnt), len(pg), 'pages en écart sur', len(jc.pages()))
for n, v in sorted(pg.items(), key=lambda x: -sum(x[1].values()))[:8]: print(n, dict(v))

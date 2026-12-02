import os, sys, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetons_charte as jc, controle_charte as c
j = jc.charge(); cc = collections.Counter(); oo = collections.Counter(); ww = collections.Counter()
for p in jc.pages():
    n = os.path.basename(p); t = open(p, encoding='utf-8').read(); r = c.mesure_page(t, j)
    ok = set(j['illustration'].get(n, {}))
    for x, k in r['illus'].items():
        if x not in ok: cc[x] += 1
    for o in r['ombres']:
        if o not in set(j['ombres_tolerees']): oo[o[:60]] += 1
    for w in r['largeurs']:
        if w not in set(j['largeurs_toleres']): ww[(w, n)] += 1
    if not re.search(r'name=["\']viewport', t): print('sans viewport', n)
print(len(cc), cc.most_common(25)); print(oo.most_common(8)); print(ww)
print(list(j.keys())); print(list(j['snap'].keys()) if 'snap' in j else '')
print(len(j['illustration']), list(j['illustration'].items())[:2])

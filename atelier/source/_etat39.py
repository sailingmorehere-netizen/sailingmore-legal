import json, os, collections, re
P = 'projets/sailingmore/stages.json'
L = json.load(open(P, encoding='utf-8'))['offres']
m = [e for e in L if not e.get('niveau')]
print(len(L), len(m), 'hors_offre', sum(1 for e in m if e.get('hors_offre')), 'prix', sum(1 for e in m if e.get('prix_eur')))
print(collections.Counter(e.get('niveau') for e in L))
print(sorted(L[0].keys()))
for f in ('scripts/_niveau58_corps.json', 'scripts/_niveau58_cache.json'):
    if os.path.exists(f):
        c = json.load(open(f)); print(f, len(c), sum(1 for v in c.values() if v))
dom = collections.Counter(re.sub(r'https?://([^/]+)/.*', r'\1', e.get('lien') or '') for e in m)
print(dom.most_common(25))
for e in m[:8]:
    print(e.get('titre'), e.get('lien'))

import json, collections, datetime, urllib.parse
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
L = d if isinstance(d, list) else max([v for v in d.values() if isinstance(v, list)], key=len)
print(sorted({k for e in L for k in e}))
M = [e for e in L if e.get('debut') in (None, '', [])]
print('manque', len(M), '/', len(L), 'hors_offre', sum(1 for e in M if e.get('hors_offre')))
h = lambda e: urllib.parse.urlparse(e.get('lien') or '').netloc
c = collections.Counter(h(e) for e in M)
for k, v in c.most_common(35):
    E = [e for e in M if h(e) == k]
    print(v, k, 'liens', len({e.get('lien') for e in E}), 'ho', sum(bool(e.get('hors_offre')) for e in E),
          '|', (E[0].get('titre') or '')[:50], E[0].get('lien'))

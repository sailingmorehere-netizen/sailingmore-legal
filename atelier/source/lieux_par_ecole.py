import json
from collections import Counter, defaultdict
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
L = d if isinstance(d, list) else d['offres']
g = defaultdict(Counter)
for o in L:
    g[o.get('ecole_slug')][o.get('lieu') or '-'] += 1
for s in ('virgins', 'sailingvirgins', 'seafarer', 'lowlife', 'slowlife', 'ventdularge', 'tiptop', 'neilson', 'debird', 'altura'):
    for k, v in g.items():
        if k and s in k:
            print(k, dict(v))
print([k for k in g if k and any(x in k for x in ('virgin', 'seaf', 'low', 'vent', 'tip', 'neil', 'bird', 'altur'))])
for i in (119, 217, 274, 561, 124, 98, 375, 377):
    o = L[i]; print(i, o['ecole_slug'], o.get('region'), o.get('pays'), o.get('type'))

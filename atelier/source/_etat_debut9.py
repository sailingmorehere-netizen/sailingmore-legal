#!/usr/bin/env python3
import json, collections, datetime
from urllib.parse import urlparse
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
L = d if isinstance(d, list) else max((v for v in d.values() if isinstance(v, list)), key=len)
print(len(L), sorted({k for e in L for k in e}))
m = [e for e in L if not e.get('debut')]
c = collections.defaultdict(list)
for e in m:
    c[urlparse(e.get('lien') or '').netloc].append(e)
print('manque', len(m), 'domaines', len(c))
for k, v in sorted(c.items(), key=lambda x: -len(x[1]))[:45]:
    print(len(v), k, len({e.get('lien') for e in v}), 'urls |', (v[0].get('titre') or '')[:70], '|', v[0].get('lien'),
          '| hors_offre', sum(bool(e.get('hors_offre')) for e in v))

import json, collections
from urllib.parse import urlparse
d = json.load(open('projets/sailingmore/stages.json'))
print([k for k in d])
print(d.get('taux'))
m = [o for o in d['offres'] if not o.get('prix_eur')]
print(len(m), sorted({k for o in d['offres'] for k in o}))
c = collections.Counter(urlparse(o.get('lien', '')).netloc for o in m)
for h, n in c.most_common(45):
    ex = [o for o in m if urlparse(o.get('lien', '')).netloc == h]
    o = ex[0]
    print(n, h, len({o['lien'] for o in ex}), o['lien'], '|', o.get('titre'), '|', o.get('prix'), o.get('devise'), o.get('prix_statut'), o.get('prix_note'))
print(json.dumps(m[0], ensure_ascii=False, indent=1))

import json, collections, sys
d = json.load(open('projets/sailingmore/stages.json'))
if isinstance(d, dict):
    d = max((v for v in d.values() if isinstance(v, list)), key=len)
keys = collections.Counter(k for e in d for k in e)
print(keys.most_common())
vide = lambda v: v in (None, '', [])
v = [e for e in d if vide(e.get('duree_jours'))]
print(len(d), 'sans duree', len(v), 'info', sum(bool(e.get('info')) for e in v))
k = next(x for x in ('ecole', 'school', 'organisme') if x in keys)
for n, c in collections.Counter(e.get(k) for e in v if not e.get('info')).most_common(40):
    ex = next(e for e in v if e.get(k) == n and not e.get('info'))
    print(c, n, '|', ex.get('url'), '|', ex.get('titre'))

import json, collections
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
L = d if isinstance(d, list) else max((v for v in d.values() if isinstance(v, list)), key=len)
print(type(d), len(L))
print(json.dumps(L[0], ensure_ascii=False)[:600])
v = lambda x: x in (None, '', [])
M = [e for e in L if not all(v(e.get(c)) for c in ('debut', 'fin', 'duree_jours', 'prix_eur'))]
print(len(M))
c = collections.Counter()
for e in M:
    if v(e.get('debut')):
        c[e.get('ecole') or e.get('organisme') or e.get('source')] += 1
print(c.most_common(20))

import json, collections
d = json.load(open('projets/sailingmore/stages.json'))
print(list(d.keys()))
L = d['offres']
print(d.get('taux'))
m = [o for o in L if o.get('prix_eur') in (None, '', 0)]
print(json.dumps(m[0], ensure_ascii=False))
c = collections.Counter(o.get('ecole') or o.get('organisme') for o in m)
print(c.most_common(15))

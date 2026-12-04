import json, collections
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
o = d if isinstance(d, list) else d.get('stages') or d.get('offres')
if isinstance(d, dict):
    print(list(d.keys())[:10])
act = [x for x in o if not x.get('hors_offre') and not x.get('info')]
print(len(o), len(act))
k = collections.Counter()
for x in o:
    k.update(x.keys())
print(k.most_common(50))
for c in ['prix_eur','debut','fin','niveau','duree_jours','lieu','image']:
    m = [x for x in act if not x.get(c)]
    print(c, len(m))
    print('  ecoles', collections.Counter(x.get('ecole') for x in m).most_common(10))
print('--- sans duree')
for x in [x for x in act if not x.get('duree_jours')]:
    print(o.index(x), '|', x.get('ecole'), '|', x.get('titre'), '|', x.get('debut'), x.get('fin'), '|', str(x.get('duree') or x.get('duree_texte') or ''))

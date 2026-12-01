import json, collections, os
d = json.load(open('projets/sailingmore/stages.json'))
L = d if isinstance(d, list) else max((v for v in d.values() if isinstance(v, list)), key=len)
print(os.path.getmtime('projets/sailingmore/stages.json'), len(L), type(d).__name__, list(d) if isinstance(d, dict) else '')
print(json.dumps(L[0], ensure_ascii=False))
print(collections.Counter(k for x in L for k in x))
A = [x for x in L if not x.get('hors_offre')]
print('affichables', len(A))
for f in ['prix_eur', 'debut', 'fin', 'duree_jours', 'niveau', 'lieu']:
    m = [x for x in A if not x.get(f)]
    print(f, len(m), collections.Counter(x.get('ecole') for x in m).most_common(8))
print('debut sans duree', sum(1 for x in A if x.get('debut') and x.get('fin') and not x.get('duree_jours')))
print('debut sans fin avec duree', sum(1 for x in A if x.get('debut') and x.get('duree_jours') and not x.get('fin')))
print('prix sans prix_eur', sum(1 for x in A if x.get('prix') and not x.get('prix_eur')))

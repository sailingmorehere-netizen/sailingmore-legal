import json, collections
d = json.load(open('projets/sailingmore/stages.json'))
l = d['offres']
m = [(i, e) for i, e in enumerate(l) if not e.get('niveau')]
print(len(l), len(m), collections.Counter((bool(e.get('hors_offre')), bool(e.get('info')), e.get('type')) for i, e in m))
print(collections.Counter(e['ecole'] for i, e in m).most_common())
for i, e in m:
    if not e.get('hors_offre') and not e.get('info'):
        print(i, e['ecole'][:18], '~', str(e.get('titre'))[:60], '~', e.get('lien'))
print(l[m[0][0]])

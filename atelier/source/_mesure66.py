import json, collections, re
d = json.load(open('projets/sailingmore/stages.json'))
L = d['offres']
vide = lambda v: v in (None, '', [])
print(collections.Counter(e.get('niveau') for e in L))
M = [e for e in L if vide(e.get('niveau'))]
print(collections.Counter(e['ecole_slug'] for e in M).most_common(12))
for e in M[:60]:
    print(e['ecole_slug'], '|', e['titre'], '|', e.get('type'), '|', e.get('debut'))

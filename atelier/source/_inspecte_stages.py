import json, collections
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
L = d if isinstance(d, list) else d['offres']
print(type(d), list(d.keys()) if isinstance(d, dict) else '')
print(L[0])
m = [o for o in L if not o.get('image')]
print(collections.Counter(o.get('image_src') for o in L))
print(len(m), len(set(o.get('lien') for o in m)))
print(m[0])
print(collections.Counter(o.get('ecole') for o in m).most_common(8))

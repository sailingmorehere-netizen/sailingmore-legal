import json
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
L = d if isinstance(d, list) else d['offres']
print(L[0])
for i, o in enumerate(L):
    if o.get('lieu') in (None, '', 0):
        print(i, '|', o.get('organisme'), '|', o.get('titre'), '|', o.get('lien'))

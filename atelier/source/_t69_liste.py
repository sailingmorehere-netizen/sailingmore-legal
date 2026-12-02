import json
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
L = d['stages'] if 'stages' in d else max((v for v in d.values() if isinstance(v, list)), key=len)
v = lambda x: x in (None, '', [])
for i, e in enumerate(L):
    if v(e.get('debut')) and not all(v(e.get(c)) for c in ('debut', 'fin', 'duree_jours', 'prix_eur')):
        print(i, e.get('ecole_slug'), '|', e.get('titre'), '|', e.get('fin'), e.get('duree_jours'), e.get('prix_eur'), '|', e.get('lien'))

import json
L = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']
for i, e in enumerate(L):
    if not e.get('niveau') and not e.get('hors_offre'):
        print(i, e['ecole_slug'][:14], '|', (e.get('titre') or '')[:60], '|', e.get('type'), '|', e.get('prix_eur'))

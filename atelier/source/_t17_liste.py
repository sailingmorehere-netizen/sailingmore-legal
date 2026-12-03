import json, collections
d = json.load(open('projets/sailingmore/stages.json'))
m = [o for o in d['offres'] if not o.get('prix_eur')]
print('hors_offre', sum(bool(o.get('hors_offre')) for o in m), 'info', sum(bool(o.get('info')) for o in m))
print(collections.Counter((bool(o.get('hors_offre')), o.get('ecole_slug')) for o in m).most_common())
for i, o in enumerate(d['offres']):
    if not o.get('prix_eur') and not o.get('hors_offre'):
        print(i, o['ecole_slug'], '|', o['titre'][:60], '|', o['lien'])

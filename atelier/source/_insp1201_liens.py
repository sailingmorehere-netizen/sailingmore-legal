import json
d = json.load(open('projets/sailingmore/stages.json'))
for e in ['Sailway', 'Urban Truant', 'De Bird', 'Segelschule Rückenwind', 'Soleil Scuola Nautica']:
    print('=====', e)
    for i, x in enumerate(d['offres']):
        if x['ecole'] == e and not x.get('hors_offre') and not x.get('duree_jours'):
            print(i, x['titre'], '|', x.get('debut'), '|', x['lien'])

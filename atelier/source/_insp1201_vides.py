import json
d = json.load(open('projets/sailingmore/stages.json'))
n = 0
for i, x in enumerate(d['offres']):
    if not x.get('hors_offre') and not x.get('prix_eur') and not x.get('debut') and not x.get('duree_jours'):
        n += 1
        print(i, x['ecole'][:18], '|', x['titre'][:75], '|', x['lien'].split('//')[-1])
print(n)

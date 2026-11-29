import json, sys
o = json.load(open('projets/sailingmore/stages.json'))['offres']
ecoles = sys.argv[1:]
for e in o:
    if e.get('debut') or e.get('hors_offre'): continue
    if ecoles and e['ecole_slug'] not in ecoles: continue
    print(e['ecole_slug'], '|', e['titre'][:60], '|', e['lien'], '|', e.get('duree_jours'), e.get('fin'))

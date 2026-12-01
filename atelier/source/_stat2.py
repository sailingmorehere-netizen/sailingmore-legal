import json, sys
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
for s in sys.argv[1:]:
    for e in d['offres']:
        if e['ecole_slug'] == s and not e.get('debut') and not e.get('hors_offre'):
            print(s, '|', e['titre'][:55], '|', e['lien'], '|', e.get('duree_jours'))

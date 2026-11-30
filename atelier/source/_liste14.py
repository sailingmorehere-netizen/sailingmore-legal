"""Offres sans date d'un ou plusieurs sites. Usage : _liste14.py fragment..."""
import json, sys
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
for e in d['offres']:
    if not e.get('debut') and not e.get('hors_offre') and any(a in e['lien'] for a in sys.argv[1:]):
        print(e.get('duree_jours'), '|', e['titre'][:90], '|', e['lien'])

"""Critère des tâches d'inspection : sort 0 si le champ de stages.json passé en argument
manque sur au plus MAX offres non « hors_offre ». Usage : verifie_stages_champs.py <champ> <max>"""
import json, sys
champ, mx = sys.argv[1], int(sys.argv[2])
p = '/opt/data/projets/sailingmore/stages.json'
L = json.load(open(p))['offres']
n = sum(1 for x in L if x.get(champ) in (None, '') and not x.get('hors_offre'))
print(champ, 'manque', n, 'max', mx)
sys.exit(0 if n <= mx else 1)

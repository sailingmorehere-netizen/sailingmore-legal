"""Tâche 40 : lieu + lat/lon/precision des offres sans lieu, d'après le titre/URL/page de l'offre.
Table explicite (ecole, fragment d'URL) -> (lieu, lat, lon, precision). Usage : python3 scripts/_remplit_lieux40.py"""
import json
P = '/opt/data/cache/claude-nuit/travail/projets/sailingmore/stages.json'
GR = ('Grèce', 39.0, 22.0, 'pays'); HR = ('Croatie', 45.1, 15.2, 'pays')
SO = ('Southampton', 50.905, -1.404, 'ville'); NL = ('Pays-Bas', 52.2, 5.3, 'pays')
MN = ('Mer du Nord', 52.2, 5.3, 'pays')
T = [
 ('Altura Vela', 'ibiza-e-formentera', ('Ibiza', 38.907, 1.432, 'ville')),
 ('Altura Vela', 'isole-pontine', ('Îles Pontines', 40.894, 12.957, 'ville')),
 ('Blue Spirit', 'ampliacion-vela-baleares', ('Baléares', 39.57, 2.65, 'pays')),
 ('Neilson', 'south-ionian-flotilla', ('Ionien sud', 39.0, 22.0, 'pays')),
 ('Neilson', 'skippered-flotilla-sailing-holiday', GR),
 ('Neilson', 'sailing/our-yachts', GR),
 ('Seafarer Sailing', 'rya-training-centres/croatia/', ('Vodice', 43.76, 15.78, 'ville')),
 ('Seafarer Sailing', 'specialist-courses/catamaran-training', ('Lefkas', 38.833, 20.711, 'ville')),
 ('Solent Boat Training', 'own-boat-tuition', SO),
 ('Solent Boat Training', 'day-skipper-theory-split-weekend', SO),
 ('Tip Top Sailing', 'flottielje-zeilen-griekenland', GR),
 ('Tip Top Sailing', 'tweeweekse-flottieljezeilvakanties', GR),
 ('Tip Top Sailing', 'griekenland-meezeilen', GR),
 ('Tip Top Sailing', 'zeilvakantie-griekenland', GR),
 ('Tip Top Sailing', 'flottielje-zeilen-turkije', ('Turquie', 39.0, 35.0, 'pays')),
 ('Tip Top Sailing', 'zeilvakanties/kroatie', HR),
 ('Tip Top Sailing', 'zeilvakanties/nederland', NL),
 ('Tip Top Sailing', 'zeezeilen', MN),
 ('Ultra Sailing', 'ultra-sailing.hr', HR),
 ('Vent du Large', 'ecosse-hebrides', ('Écosse', 56.5, -4.2, 'pays')),
 ('Sailing Xperience', 'monohull-training', GR),
 ('Sailing Xperience', 'catamaran-training', GR),
 ('Sailing Xperience', 'flotilla-saronics', ('Saronique', 37.7, 23.5, 'pays')),
 ('Sailing Xperience', 'yachtmaster-training-uk', ('Royaume-Uni', 54.0, -2.5, 'pays')),
 ('Lagoo Segelschule Zürich', '-split', ('Split', 43.508, 16.44, 'ville')),
 ('Sailing Virgins', 'greece-flotilla', GR),
 ('Segelschule Schluchsee', 'sks-sss-shs-yachtsegeln', ('Schluchsee', 47.817, 8.18, 'ville')),
 ('Segelschule Schluchsee', 'skippertraining', ('Schluchsee', 47.817, 8.18, 'ville')),
]
d = json.load(open(P, encoding='utf-8'))
n = 0
for e in d['offres']:
    if e.get('lieu'):
        continue
    for ec, frag, (l, la, lo, pr) in T:
        if e['ecole'] == ec and frag in e['lien']:
            e['lieu'], e['lat'], e['lon'], e['precision'] = l, la, lo, pr
            n += 1
            break
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('remplis', n)

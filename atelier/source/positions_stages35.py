"""Tâche 35 : offres qui ont une commune mais pas de coordonnées, donc absentes de stages-proches.json.
Centre de la commune (København : la rue Lautrupskaj), relevé sur Nominatim le 01/12/2026.
Rejouable. Usage : python3 scripts/positions_stages35.py [--ecrit]"""
import json, os, sys

DOSSIER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'projets/sailingmore')
FICHIERS = ('stages.json', 'stages-ajout-2026-11-25.json')
POSITIONS = {
    'Vila Nova de Gaia (Porto)': (41.129, -8.606),
    'Idskenhuizen (Friesland)': (52.928, 5.716),
    'Kudelstaart (Westeinderplassen)': (52.234, 4.750),
    'Schluchsee (Baden-Württemberg)': (47.819, 8.177),
    'Überlingen (Bodensee)': (47.766, 9.161),
    'København Ø (Lautrupskaj)': (55.713, 12.589),
}

for nom in FICHIERS:
    P = os.path.join(DOSSIER, nom)
    d = json.load(open(P, encoding='utf-8'))
    n = 0
    for o in d['offres']:
        if o.get('lieu') in POSITIONS and (o.get('lat') is None or o.get('lon') is None):
            o['lat'], o['lon'] = POSITIONS[o['lieu']]
            o['precision'] = 'ville'
            n += 1
    print(f'{nom} : positions +{n}')
    if '--ecrit' in sys.argv and n:
        json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

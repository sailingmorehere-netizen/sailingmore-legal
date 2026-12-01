# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 36 : lieu des offres de stages restées sans lieu, relevé à la main sur la page `lien` le 01/12/2026
(modèle : lieux_stages63.py). Seulement un lieu nommé par la page pour cette offre ; lat/lon = centre de la
commune (vérifié sur Nominatim). Les pages rubrique reçoivent hors_offre (réversible).
Usage : python3 scripts/lieux_stages36.py [--ecrit]"""
import json, os, sys

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'projets/sailingmore/stages.json')

GRC = ('GRC', 'Grèce', 'Grèce')
B = 'https://seafarersailing.co.uk/'
N = 'https://www.neilson.co.uk/'
V = 'https://ventdularge.org/formation-voilier/'
S = 'https://sailingvirgins.com/'
# lien -> (lieu, lat, lon, (pays, pays_nom, region) = lieu hors du pays inscrit, sinon None)
LIEUX = {
    N + 'beach/stay-and-sail': ('Paleros', 38.783, 20.883, None),                 # « Based at Vounaki Beach Club »
    N + 'sailing/courses/icc-assessment': ('Paleros', 38.783, 20.883, None),      # « Vounaki Marina, Paleros »
    N + 'sailing/courses/competent-crew': ('Paleros', 38.783, 20.883, GRC),
    N + 'sailing/courses/day-skipper-course': ('Paleros', 38.783, 20.883, GRC),
    B + 'rya-training-centres/specialist-courses/big-boat-sailing/': ('Kiato', 38.009, 22.751, None),
    V + 'stage-manoeuvre-voilier-port-amarrages/': ('La Rochelle', 46.160, -1.152, None),
    V + 'stage-ecole-voile-transat-retour/': ('Le Marin', 14.525, -60.962,       # « Du Marin (Martinique) à Horta »
                                              ('MTQ', 'Martinique', 'Antilles')),
    'http://bluespirit.es/habilitacion-vela/': ('Valence', 39.470, -0.376, None),  # Real Club Náutico de Valencia
    'https://www.oltremare.it/apnea-a-vela-luglio-2027/': ('Lido degli Estensi', 44.669, 12.243,
                                                           ('ITA', 'Italie', 'Italie')),  # « Imbarco e sbarco »
    'https://sailingxperience.com/arctic-sailing-xperience': ('Tromsø', 69.652, 18.956,
                                                             ('NOR', 'Norvège', 'Norvège')),
}
RUBRIQUE = 'page rubrique : plusieurs cours ou destinations'
HORS = {
    N + 'beach/activities/dinghy-sailing-holidays': RUBRIQUE,
    B + 'advice/skippered-flotilla-sailing/': 'article de conseil : flottilles de plusieurs destinations',
    V + 'sejours-educatifs-jeunes-en-difficultes/': 'présentation du programme éducatif, sans date, prix ni inscription',
    'https://ecoledecroisiereslowlife.com/stage-de-voile-sur-mesure-voilier-habitable-apprendre-la-voile':
        'page rubrique : tous les stages de l’école',
    **{S + c: RUBRIQUE for c in ('courses', 'sailing/intro-to-sailing', 'sailing/beginner', 'sailing/monohull',
                                 'sailing/girls-only', 'sailing/luxury', 'sailing/performance',
                                 'sailing/exvirgins-week', 'sailing/catamaran')},
}


def main():
    d = json.load(open(P, encoding='utf-8'))
    n = h = 0
    for o in d['offres']:
        if o.get('lieu') or o.get('hors_offre'):
            continue
        if o['lien'] in LIEUX:
            lieu, lat, lon, pays = LIEUX[o['lien']]
            o.update(lieu=lieu, lat=lat, lon=lon, precision='ville')
            if pays:
                o.update(pays=pays[0], pays_nom=pays[1], region=pays[2])
            n += 1
        elif o['lien'] in HORS:
            o.update(hors_offre=True, hors_offre_motif=HORS[o['lien']] + ' (tâche 36, 01/12/2026)')
            h += 1
    print(f'lieu +{n} ; hors_offre +{h}')
    if '--ecrit' in sys.argv:
        json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()

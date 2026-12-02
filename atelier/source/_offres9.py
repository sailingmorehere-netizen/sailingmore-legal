#!/usr/bin/env python3
import json, sys
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
for dom in sys.argv[1:]:
    print('=====', dom)
    for e in d['offres']:
        if dom in e['lien']:
            print(' ', e.get('debut') or '----------', e.get('fin') or '', e.get('duree_jours'), 'H' if e.get('hors_offre') else '', '|', e['titre'][:90], '|', e['lien'].split(dom)[-1])

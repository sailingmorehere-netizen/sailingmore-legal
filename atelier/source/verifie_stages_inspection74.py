#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Critères des tâches posées par l'inspection du 03/12/2026 (tâche 74). Sort 0 quand c'est fait.

    garde      verifie_stages_non_regression.py accepte la base actuelle et refuse la même base à
               laquelle on retire 60 durées, ou 20 lieux
    rubriques  les quatre pages de rubrique UKSA ne sont plus comptées comme des stages
    titres     aucun titre d'offre active ne porte de texte d'habillage, de prix collé ou de slogan"""
import json
import os
import re
import sys
import tempfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(RACINE, 'projets/sailingmore/stages.json')
CONTROLE = os.path.join(RACINE, 'scripts/verifie_stages_non_regression.py')
RUBRIQUES = ('/course/yachting/', '/course/shorebased/', '/course/workboat/', '/course/powerboat-and-personal-watercraft/')
HABILLAGE = re.compile(r'Hour Glass|Star Outline|[€£]\s?\d|^Exclusief Zeilinstituut')


def controle(base):
    """Code de sortie du contrôle de non-régression sur `base`, posée dans une racine temporaire."""
    import contextlib
    import io
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(os.path.join(t, 'projets/sailingmore'))
        os.makedirs(os.path.join(t, 'scripts'))
        json.dump(base, open(os.path.join(t, 'projets/sailingmore/stages.json'), 'w', encoding='utf-8'))
        code = compile(open(CONTROLE, encoding='utf-8').read(), CONTROLE, 'exec')
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(code, {'__name__': 'controle', '__file__': os.path.join(t, 'scripts', os.path.basename(CONTROLE))})
        except SystemExit as e:
            return e.code
    return None


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    base = json.load(open(F, encoding='utf-8'))
    actives = [o for o in base['offres'] if not o.get('hors_offre')]
    if mode == 'garde':
        fautes = []
        if controle(base) != 0:
            fautes.append('la base actuelle est refusée')
        for champ, n in (('duree_jours', 60), ('lieu', 20)):
            b = json.loads(json.dumps(base))
            for o in [o for o in b['offres'] if not o.get('hors_offre') and o.get(champ)][:n]:
                o[champ] = None
            if controle(b) == 0:
                fautes.append(f'une perte de {n} valeurs de {champ} passe sans refus')
    elif mode == 'rubriques':
        fautes = ['encore active : ' + o['titre'] for o in actives if o['lien'].endswith(RUBRIQUES)]
    elif mode == 'titres':
        fautes = ['titre à nettoyer : ' + o['titre'] for o in actives if HABILLAGE.search(o['titre'])]
    else:
        print(__doc__)
        return 2
    for f in fautes:
        print(f)
    print('OK' if not fautes else f'{len(fautes)} point(s) à reprendre')
    return 1 if fautes else 0


sys.exit(main())

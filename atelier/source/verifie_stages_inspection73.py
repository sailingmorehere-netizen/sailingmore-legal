#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Critères des tâches posées par l'inspection 73 (04/12/2026).

    python3 scripts/verifie_stages_inspection73.py pose        # les relevés de la passe sont dans la base
    python3 scripts/verifie_stages_inspection73.py fourchettes # Seafarer : la fourchette écrite est gardée
    python3 scripts/verifie_stages_inspection73.py images      # au plus 12 offres actives sans image
    python3 scripts/verifie_stages_inspection73.py demande     # au moins 40 offres sans date disent « sur demande »
    python3 scripts/verifie_stages_inspection73.py critere     # verifie_champ_stages.py sait compter les seules actives
"""
import json
import os
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
F = os.path.join(RACINE, 'projets/sailingmore/stages.json')


def main():
    quoi = sys.argv[1] if len(sys.argv) > 1 else 'pose'
    offres = json.load(open(F, encoding='utf-8'))['offres']
    act = [o for o in offres if not o.get('hors_offre') and not o.get('info')]
    if quoi == 'pose':
        vides = [o['titre'] for o in act if o.get('duree_jours') in (None, '') and (
            o.get('lien', '').endswith(('rya-day-skipper-shorebased-theory/', 'rya-coastal-skipper-shorebased-theory/',
                                       'segel-einfuehrungs-schnupperkurs-halbtageskurs'))
            or o.get('titre', '').startswith(('Praktický výcvik', 'Kezdő 2 hétvégés', 'Regattatraining, leçon à deux')))]
        ok, msg = not vides, f'{len(vides)} durée(s) de la passe 73 absente(s)'
    elif quoi == 'fourchettes':
        noms = ('RYA Competent Crew Course', 'RYA Day Skipper Practical Course',
                'RYA Coastal Skipper Practical Course', 'RYA Start Yachting Course')
        c = [o for o in act if o.get('ecole') == 'Seafarer Sailing' and o.get('titre') in noms]
        sans = [o['titre'] for o in c if not (o.get('duree_texte') or o.get('duree_jours'))]
        page = open(os.path.join(ICI, 'stages_page.py'), encoding='utf-8').read()
        ok = not sans and 'duree_texte' in page
        msg = f'{len(sans)} offre(s) sans durée écrite ; stages_page.py lit duree_texte : {"duree_texte" in page}'
    elif quoi == 'images':
        n = sum(not o.get('image') for o in act)
        ok, msg = n <= 12, f'{n} offres actives sans image (au plus 12)'
    elif quoi == 'demande':
        n = sum(bool(o.get('sur_demande') and o.get('sur_demande_src')) for o in act if not o.get('debut'))
        page = open(os.path.join(ICI, 'stages_page.py'), encoding='utf-8').read()
        ok = n >= 40 and 'sur_demande' in page
        msg = f'{n} offres sans date marquées sur demande avec source (40 attendues) ; page : {"sur_demande" in page}'
    elif quoi == 'critere':
        r = subprocess.run([sys.executable, os.path.join(ICI, 'verifie_champ_stages.py'), '--aide'],
                           capture_output=True, text=True)
        ok = '--actives' in r.stdout
        msg = 'verifie_champ_stages.py --aide annonce --actives' if ok else 'verifie_champ_stages.py ignore --actives'
    else:
        ok, msg = False, 'critère inconnu : ' + quoi
    print(('OK ' if ok else 'NON ') + msg)
    return 0 if ok else 1


sys.exit(main())

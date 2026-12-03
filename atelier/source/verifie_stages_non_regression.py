#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""La base des stages n'est pas revenue en arrière. Sort 0 si projets/sailingmore/stages.json tient les
planchers ci-dessous, 1 sinon. Relatif à la racine du projet (/opt/data ou la copie de travail).

Né le 01/12/2026 : la copie portait 645 offres (613 sans lieu) alors que le site en ligne en publiait 938.
Les planchers sont posés un peu sous la base de 986 offres : ils tolèrent un tri (`hors_offre`), pas un
retour à un vieux relevé. Les baisser est une décision à écrire dans claude/decisions-prises.md."""
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(RACINE, 'projets/sailingmore/stages.json')
TOTAL_MIN = 970          # offres dans la base, hors_offre compris
OFFRES_MIN = 820         # offres hors hors_offre (03/12/2026, tâches 83 et 84 : pages qui ne sont pas des stages)
TAUX_MIN = {'lieu': 0.92, 'niveau': 0.62, 'prix_eur': 0.80, 'duree_jours': 0.55, 'debut': 0.40}


def main():
    toutes = json.load(open(F, encoding='utf-8'))['offres']
    offres = [o for o in toutes if not o.get('hors_offre')]
    fautes = 0
    for nom, vu, mini in (('offres dans la base', len(toutes), TOTAL_MIN),
                          ('offres hors hors_offre', len(offres), OFFRES_MIN)):
        print(f'{nom} : {vu} (plancher {mini})')
        fautes += vu < mini
    for champ, mini in TAUX_MIN.items():
        t = sum(1 for o in offres if o.get(champ) not in (None, '', 0)) / len(offres) if offres else 0
        print(f'{champ} : {t:.0%} rempli (plancher {mini:.0%})')
        fautes += t < mini
    print('OK' if not fautes else f'RÉGRESSION : {fautes} plancher(s) non tenu(s) dans {F}')
    return 1 if fautes else 0


sys.exit(main())

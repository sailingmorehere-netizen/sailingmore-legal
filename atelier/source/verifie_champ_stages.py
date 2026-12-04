#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Usage: verifie_champ_stages.py [--actives] <champ> <objectif_manquants> [chemin stages.json]
       verifie_champ_stages.py --aide

--actives  ne compte que les offres actives : ignore celles marquées hors_offre ou info.
           Sans cette option, toutes les offres sont comptées (comportement d'origine).
--aide     affiche ce texte.

Le seuil est un OBJECTIF, pas une barrière (Nicolas, 28/11/2026 : « faut que t'aies une marge
d'erreur sur ça, c'était un objectif vu à la hausse » — puis « sur les autres objectifs fixés
aussi »). La règle et la marge d'erreur vivent dans `objectifs_progres.py` : un seul chemin pour
tous les critères chiffrés.

Sort 0 si l'objectif est atteint, si le compteur a progressé d'au moins 1 % de la base depuis le
meilleur relevé, ou au premier relevé. Sort 1 seulement si rien n'a bougé.
"""
import json, sys, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from objectifs_progres import juger, sortie  # noqa: E402

args = sys.argv[1:]
if '--aide' in args:
    print(__doc__)
    sys.exit(0)
actives = '--actives' in args
args = [a for a in args if a != '--actives']

champ, objectif = args[0], int(args[1])
p = args[2] if len(args) > 2 else'/opt/data/projets/sailingmore/stages.json'

d = json.load(open(p, encoding='utf-8'))
L = max([v for v in d.values() if isinstance(v, list)], key=len) if isinstance(d, dict) else d
cle = f'stages.json:{champ}'
if actives:
    L = [e for e in L if not e.get('hors_offre') and not e.get('info')]
    cle += ':actives'  # relevé à part : changer de compte ne doit pas passer pour un progrès
total = len(L)
manquants = sum(1 for e in L if e.get(champ) in (None, ''))
ok, msg = juger(cle, manquants, objectif, sens='min', base=total)
sortie(ok, champ, f'{total - manquants}/{total} remplis{" (offres actives)" if actives else ""}, {msg}')

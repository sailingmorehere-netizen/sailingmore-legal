"""Tâche 35 : offres publiables absentes de stages-proches.json, et les 13 retirées."""
import os, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
os.environ.update(SAILINGMORE_RACINE=str(R), SITE_ROOT=str(R))
sys.path.insert(0, str(R / 'scripts'))
import stages_page as S  # noqa: E402
d = S.charger()['offres']
for o in d:
    if S.affichable(o):
        p = S._avec_position(o)
        if p.get('lat') is None or p.get('lon') is None or not p.get('lien'):
            print('ABSENTE', o.get('ecole'), '|', o.get('titre'), '| lieu', o.get('lieu'), '| pays', o.get('pays'), o.get('pays_nom'), '|', o.get('lien'))
for o in d:
    if 'tâche 36' in (o.get('hors_offre_motif') or ''):
        print('HORS36', o.get('titre'), '|', o.get('hors_offre_motif'))

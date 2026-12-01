"""Reconstruit les stages de la copie avec les vrais modules (`stages_page`, `clics_sortants`), dans
cache/rhum/site et son miroir projets/sailingmore/site. Rien hors de la copie."""
import os, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
os.environ.update(SAILINGMORE_RACINE=str(R), SITE_ROOT=str(R))
os.environ.pop('SITE_PUBLIE', None)
sys.path.insert(0, str(R / 'scripts'))
import stages_page  # noqa: E402
import clics_sortants  # noqa: E402

for dossier in (R / 'cache/rhum/site', R / 'projets/sailingmore/site'):
    print(dossier, ':', stages_page.ecrire_page(dossier), 'offres publiables ;',
          len(clics_sortants.ecrire(dossier)), 'adresses go.php')

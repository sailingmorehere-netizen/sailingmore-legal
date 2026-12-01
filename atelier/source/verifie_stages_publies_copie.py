"""Le critère `verifie_stages_publies.py`, inchangé, pointé sur la copie de travail (sans SITE_ROOT, il
lit /opt/data, donc pas ce qu'on vient de reconstruire ici)."""
import os, runpy
from pathlib import Path
R = Path(__file__).resolve().parent.parent
os.environ['SITE_ROOT'] = str(R)
os.environ.pop('SITE_PUBLIE', None)
print('racine contrôlée :', R)
runpy.run_path(str(R / 'scripts/verifie_stages_publies.py'), run_name='__main__')

"""Contrôle sans écriture : stages_page importé sans variable vise-t-il la copie ?"""
import os, sys
from pathlib import Path
ici = Path(__file__).resolve().parent
sys.path.insert(0, str(ici))
os.environ.pop('SAILINGMORE_RACINE', None)
import stages_page
print(stages_page.JSON, stages_page.SITE, sep='\n')
sys.exit(0 if stages_page.ICI == ici.parent else 1)

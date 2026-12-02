"""Tâche 76 : rejoue sur les trois pages reconstruites (stages, regates, equivalences) les passes d'habillage de
`sortir_le_site` (mer, barre, pied ©, équilibre, langue, vérification), dans le même ordre. Les fonctions
parcourent tout `A.SITE` : on leur donne un dossier réduit à ces pages, puis on recopie le résultat.
ATTENTION : `accueil_site.SITE` vaut /opt/data/projets/... (hors copie) ; la copie est ciblée explicitement."""
import os, sys, shutil
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from pathlib import Path
import accueil_site as A
import copyright_site
COPIE = (Path(ICI).parent / 'projets' / 'sailingmore' / 'site').resolve()
assert str(COPIE).startswith('/opt/data/cache/claude-nuit/travail/'), COPIE
STAGE = Path(ICI).parent / '_essai76' / 'stage'
if STAGE.exists():
    shutil.rmtree(STAGE)
STAGE.mkdir(parents=True)
PAGES = ['stages.html', 'regates.html', 'equivalences.html']
for p in PAGES:
    shutil.copy2(COPIE / p, STAGE / p)
A.SITE = STAGE
print('mer', A.poser_mer_partout())
print('barre', A.poser_entete_partout())
try:
    print('pied', copyright_site.poser_pied(STAGE))
except Exception as e:
    print('pied non posé', e)
print('équilibre', A.poser_equilibre(STAGE))
print('langue', A.poser_langue_partout())
print('vérification', A.poser_verification_partout())
for p in PAGES:
    shutil.copy2(STAGE / p, COPIE / p)
shutil.rmtree(STAGE)

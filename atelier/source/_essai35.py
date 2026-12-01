"""Tâche 35 : la barrière laisse passer la base saine et refuse la base à 645 offres, sans rien écrire."""
import os, py_compile, shutil, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent
os.environ['SAILINGMORE_RACINE'] = str(R)
sys.path.insert(0, str(R / 'scripts'))
sys.path.append(str(R / '_stub25'))  # clics_sortants manque dans la copie : bouchon de la tâche 25
for n in ('stages_page.py', 'atelier_pousser.py'):
    py_compile.compile(str(R / 'scripts' / n), doraise=True)
import stages_page as S
assert S.JSON == R / 'projets/sailingmore/stages.json'
print('base saine : offres chargées', len(S.charger()['offres']))
faux = Path(tempfile.mkdtemp(prefix='_essai35_', dir=R))
(faux / 'projets/sailingmore').mkdir(parents=True)
S.JSON = faux / 'projets/sailingmore/stages.json'
for cas, source in (('base à 645', R / 'projets/sailingmore/stages.json.bak-avant-restauration-34'), ('base absente', None)):
    if source:
        shutil.copyfile(source, S.JSON)
    else:
        S.JSON = faux / 'vide/projets/sailingmore/stages.json'
    for nom, f in (('ecrire_page', S.ecrire_page), ('ecrire_ecoles', S.ecrire_ecoles)):
        try:
            f(faux / 'site')
            raise SystemExit(f'ÉCHEC : {nom} a écrit ({cas})')
        except S.BaseRevenueEnArriere as e:
            print(cas, nom, 'refusé :', e)
    assert not (faux / 'site/stages.html').exists() and not (faux / 'site/stages-proches.json').exists()
print('OK, dossier d\'essai :', faux.name)

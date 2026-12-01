import sys,json
from pathlib import Path
sys.path.insert(0,'scripts')
import os
os.environ['SAILINGMORE_RACINE']=os.getcwd()
import types
sys.modules['clics_sortants']=types.SimpleNamespace(lien=lambda u,*a,**k:u)  # module absent de la copie
import stages_page as S
D=Path('_t36_build')
print('publiables',S.ecrire_page(D),'| pages ecole',S.ecrire_ecoles(D))
L=json.load(open(D/'stages-proches.json'))['o']
for r in L:
    if r[5] in ('Paleros','Kiato','La Rochelle','Le Marin','Valence','Lido degli Estensi','Tromsø'): print(r[4],'|',r[3][:40],'|',r[5],r[6],r[0],r[1],r[2])

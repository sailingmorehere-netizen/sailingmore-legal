"""Tâche 35 : reconstruit les stages à part avec les vrais modules, compare au publié, et vérifie que
chaque lien go.php publié est dans la liste blanche. N'écrit que dans _essai35_controle/."""
import json, os, re, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
os.environ.update(SAILINGMORE_RACINE=str(R), SITE_ROOT=str(R))
sys.path.insert(0, str(R / 'scripts'))
import stages_page as S  # noqa: E402
import clics_sortants as C  # noqa: E402

pub, essai = R / 'cache/rhum/site', R / '_essai35_controle'
print('modules :', S.__file__, C.__file__)
S.ecrire_page(essai)
C.ecrire(essai)
for n in ('stages.html', 'stages-proches.json', 'stages-proches.js', 'go-liens.json', 'go.php'):
    a, b = (essai / n).read_bytes(), (pub / n).read_bytes()
    print(n, 'identique' if a == b else f'DIFFÈRE (essai {len(a)} o, publié {len(b)} o)',
          '| miroir projets/ :', ((R / 'projets/sailingmore/site' / n).read_bytes() == b)
          if (R / 'projets/sailingmore/site' / n).exists() else 'absent')

for nom, dossier in (('publié', pub), ('essai', essai)):
    carte = json.loads((dossier / 'go-liens.json').read_text(encoding='utf-8'))
    for n in ('stages.html', 'stages-proches.json'):
        ids = set(re.findall(r'go\.php\?id=([0-9a-f]{8})', (dossier / n).read_text(encoding='utf-8')))
        print(f'{nom} {n} : {len(ids)} identifiants go.php, {len(ids - set(carte))} hors liste blanche',
              sorted(carte.get(i, i) for i in ids - set(carte))[:40])

att = json.loads((R / 'projets/sailingmore/go-liens-attendu.json').read_text(encoding='utf-8'))
carte = json.loads((pub / 'go-liens.json').read_text(encoding='utf-8'))
print('attendu perdues', len(set(att) - set(carte)), '| en plus', len(set(carte) - set(att)),
      '| cibles changées', sum(carte.get(k) != v for k, v in att.items()))

glisse = json.loads(S.GLISSE.read_text(encoding='utf-8'))['offres']
lignes = json.loads((pub / 'stages-proches.json').read_text(encoding='utf-8'))['o']
servis = {(l[10].split('&')[0], l[3]) for l in lignes}
cle = lambda o: (C.lien(o['lien']), o['titre'])
vis = [o for o in glisse if S.affichable(o)]
print(f'glisse : {len(glisse)} dans le fichier, {len(vis)} affichables, '
      f'{sum(cle(o) in servis for o in vis)} servies, {sum(C.identifiant(o["lien"]) in carte for o in vis)} dans la liste blanche')
ajout = json.loads(S.AJOUT.read_text(encoding='utf-8'))['offres'] if S.AJOUT.exists() else None
print('ajout 25/11 :', 'ABSENT' if ajout is None else f'{len(ajout)} offres')

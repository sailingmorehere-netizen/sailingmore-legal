"""Quels champs remplis dans une sauvegarde/copie de stages sont vides dans la base courante (clé lien+titre)."""
import json, glob, os, time
R = '/opt/data/cache/claude-nuit/travail'
os.chdir(R)
cur = json.load(open('projets/sailingmore/stages.json'))['offres']
idx = {}
for o in cur:
    idx.setdefault((o.get('lien'), o.get('titre')), o)
CH = ('duree_jours', 'niveau', 'prix_eur', 'debut', 'lieu')
for f in sorted(glob.glob('projets/sailingmore/stages*.json*') + glob.glob('cache/*stages*.json') + glob.glob('cache/*/*stages*.json'), key=os.path.getmtime):
    try:
        d = json.load(open(f))
        L = d['offres']
    except Exception:
        continue
    n = {c: 0 for c in CH}
    for x in L:
        o = idx.get((x.get('lien'), x.get('titre')))
        if o and not o.get('hors_offre'):
            for c in CH:
                if x.get(c) not in (None, '') and o.get(c) in (None, ''):
                    n[c] += 1
    print(time.strftime('%d/%m %H:%M', time.localtime(os.path.getmtime(f))), f, len(L), n)
print('--- scripts recents')
for f in sorted(glob.glob('scripts/*'), key=os.path.getmtime)[-60:]:
    if any(k in f for k in ('dur', 'stage', 'date', 'prix', 'niveau', 'lieu')):
        print(time.strftime('%d/%m %H:%M', time.localtime(os.path.getmtime(f))), f)
print(time.strftime('%d/%m %H:%M', time.localtime(os.path.getmtime('projets/sailingmore/stages.json'))))

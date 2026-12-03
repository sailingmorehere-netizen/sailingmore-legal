import json, os
os.chdir('/opt/data/cache/claude-nuit/travail')
for f in ('cache/stages.avant-t74.json', 'projets/sailingmore/stages.json'):
    L = json.load(open(f))['offres']
    a = [o for o in L if not o.get('hors_offre')]
    print(f, len(L), len(a))
    for c in ('prix_eur', 'prix', 'debut', 'fin', 'niveau', 'duree_jours', 'lieu', 'image'):
        print(' ', c, 'toutes', sum(o.get(c) in (None, '') for o in L), 'actives', sum(o.get(c) in (None, '') for o in a))

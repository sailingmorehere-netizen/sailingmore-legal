"""Tâche 35 : en ligne / publié dans la copie / essai — par couple (lien, titre)."""
import json
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent.parent
E = R / '_essai35_controle'
L = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
J = {'ligne': E / 'live-proches.json', 'copie': R / 'cache/rhum/site/stages-proches.json', 'essai': E / 'stages-proches.json'}
cles = {k: Counter((l[10].split('&')[0], l[3]) for l in L(p)['o']) for k, p in J.items()}
for k, p in J.items():
    d = L(p)
    print(k, len(d['o']), 'lignes, maj', d.get('maj'), '; couples distincts', len(cles[k]))
for a, b in (('ligne', 'essai'), ('copie', 'essai')):
    print(f'-- perdues {a} → {b} : {sum((cles[a] - cles[b]).values())} ; neuves : {sum((cles[b] - cles[a]).values())}')
    for c in list((cles[a] - cles[b]))[:30]:
        print('   -', c)
    if a == 'copie':
        for c in list((cles[b] - cles[a]))[:30]:
            print('   +', c)
go = L(E / 'live-go.json')
carte = L(E / 'go-liens.json')
for k in J:
    ids = {c[0].split('id=')[-1] for c in cles[k]}
    print(k, 'ids hors liste en ligne', len(ids - set(go)), '| hors liste essai', len(ids - set(carte)))
print('liste en ligne', len(go))
sources = {}
for f in ('stages.json', 'stages-ajout-2026-11-25.json', 'stages-ajout-disciplines-2026-11-29.json'):
    sources[f] = {o.get('lien') for o in L(R / 'projets/sailingmore' / f)['offres']}
import zlib
ident = lambda u: format(zlib.crc32(u.encode()) & 0xFFFFFFFF, '08x')
manq = {c[0].split('id=')[-1] for c in cles['essai']} - set(carte)
for f, s in sources.items():
    print(f, 'adresses hors liste blanche', len({u for u in s if u and ident(u) in manq}))

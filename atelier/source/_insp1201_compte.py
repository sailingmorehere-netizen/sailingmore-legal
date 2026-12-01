"""Compare les lignes de stages-proches.json : ma reconstruction et la sortie cache/rhum (antérieure)."""
import json, collections
A = json.load(open('projets/sailingmore/site/stages-proches.json'))['o']
B = json.load(open('cache/rhum/site/stages-proches.json'))
B = B['o'] if isinstance(B, dict) else B
cle = lambda l: (l[3], l[4])
a, b = collections.Counter(map(cle, A)), collections.Counter(map(cle, B))
print('reconstruit', len(A), '| cache/rhum', len(B))
print('retirées', sum((b - a).values()), '| ajoutées', sum((a - b).values()))
for t, e in (b - a):
    print(' -', e, '|', t[:60])
for t, e in list(a - b)[:10]:
    print(' +', e, '|', t[:60])

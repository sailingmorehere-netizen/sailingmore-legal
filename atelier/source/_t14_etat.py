import json, collections
d = json.load(open('projets/sailingmore/stages.json'))
O = d['offres']
print(list(O[0]))
print(O[0])
m = [e for e in O if not e.get('debut')]
print(len(O), len(m), 'hors_offre', sum(1 for e in m if e.get('hors_offre')))
c = collections.defaultdict(list)
for e in m:
    c[e['ecole_slug']].append(e)
for k, v in sorted(c.items(), key=lambda a: -len(a[1]))[:40]:
    print(k, len(v), 'liens', len({y['lien'] for y in v}), '|', v[0]['titre'][:40], v[0]['lien'], '|', v[-1]['lien'])

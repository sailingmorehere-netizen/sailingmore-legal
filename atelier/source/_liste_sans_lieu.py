import json, collections
R = '/opt/data/cache/claude-nuit/travail/projets/sailingmore/'
L = json.load(open(R + 'stages.json'))['offres']
miss = {e['ecole'] for e in L if not e.get('lieu')}
for s in sorted(miss):
    c = collections.Counter((e['lieu'], e['lat'], e['lon'], e['precision']) for e in L if e['ecole'] == s and e.get('lieu'))
    print(s, c.most_common(6))
print(collections.Counter(e['precision'] for e in L))
E = json.load(open(R + 'ecoles.json'))
for x in E:
    if x['nom'] in miss:
        print({k: v for k, v in x.items() if k not in ('urls',)})

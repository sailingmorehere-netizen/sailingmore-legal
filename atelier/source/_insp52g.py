import json
d=json.load(open('projets/sailingmore/stages.json'));L=d['offres'] if isinstance(d,dict) else d
for e in L:
    if not e.get('lat'): print(json.dumps(e,ensure_ascii=False)[:700])
for e in L:
    if 'ortola' in (e.get('lieu') or '') and e.get('lat'):
        print({k:e.get(k) for k in('lieu','lat','lon','precision')}); break
b=json.load(open('projets/sailingmore/bourses.json'));B=b if isinstance(b,list) else [v for v in b.values() if isinstance(v,list)][0]
for e in B:
    if not e.get('lat'): print(json.dumps(e,ensure_ascii=False)[:700])

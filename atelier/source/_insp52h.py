import json,collections
d=json.load(open('projets/sailingmore/stages.json'));L=d['offres'] if isinstance(d,dict) else d
print(collections.Counter(e.get('precision') for e in L))
for e in L:
    if e.get('precision') not in ('inconnue',None) and e.get('pays')=='VGB': print({k:e.get(k) for k in('lieu','lat','lon','precision')}); break
for e in L:
    if e.get('precision')=='zone': print({k:e.get(k) for k in('lieu','lat','lon','precision')}); break
txt=open('projets/sailingmore/stages.json',encoding='utf-8').read(); print('\\u' in txt, txt[:60])

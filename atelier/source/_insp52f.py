import json
d=json.load(open('projets/sailingmore/stages.json'));L=d['offres'] if isinstance(d,dict) else d
print(len(L))
n=sum(1 for e in L if not e.get('duree_jours') and e.get('debut') and e.get('fin'))
print('duree derivable',n)
print([(e.get('id'),e.get('lieu'),e.get('titre')) for e in L if not e.get('lat')][:3])
b=json.load(open('projets/sailingmore/bourses.json'));B=b if isinstance(b,list) else [v for v in b.values() if isinstance(v,list)][0]
print([{k:v for k,v in e.items() if k in('id','lieu','port','nom','titre','lat')} for e in B if not e.get('lat')])
r=json.load(open('projets/sailingmore/regates.json'));R=r if isinstance(r,list) else [v for v in r.values() if isinstance(v,list)][0]
m=[e for e in R if not e.get('lien')];print(len(m),json.dumps(m[0],ensure_ascii=False)[:400])
import collections
print(collections.Counter(e.get('source') for e in m).most_common(5))
import os;print(os.path.exists('scripts/verifie_base_champ.py'))

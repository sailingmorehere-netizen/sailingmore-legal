import json,collections
d=json.load(open('projets/sailingmore/stages.json'))
O=d['offres'];A=[o for o in O if not o.get('hors_offre')]
M=[o for o in A if not o.get('lieu')]
print(len(O),len(A),len(M))
print(collections.Counter(o['ecole'] for o in M))
for o in M: print(O.index(o),json.dumps({k:v for k,v in o.items() if k not in('image','description') and v not in(None,'')},ensure_ascii=False))
print([o for o in A if o.get('lat')][0])
print(collections.Counter(str(o.get('precision')) for o in A))
print(collections.Counter(str(o.get('hors_offre')) for o in O).most_common(12))
E=json.load(open('projets/sailingmore/ecoles.json'))
L=E if isinstance(E,list) else E.get('ecoles',E)
names={o['ecole'] for o in M}
for e in (L if isinstance(L,list) else L.values()):
    if any(n in str(e.get('nom',e.get('name',''))) for n in names): print(json.dumps(e,ensure_ascii=False))

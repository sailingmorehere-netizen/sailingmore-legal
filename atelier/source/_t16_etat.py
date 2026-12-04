import json,collections
d=json.load(open('projets/sailingmore/stages.json'))
L=d['offres']
M=[o for o in L if o.get('prix_eur') in (None,'',0)]
print(len(M),d.get('taux'))
print(collections.Counter(o.get('ecole') for o in M).most_common(60))
print(collections.Counter(k for o in M for k in o if k.startswith(('hors','info','prix'))))
print(json.dumps(M[0],ensure_ascii=False))
for i,o in enumerate(L):
    if o in M:
        print(i,o.get('ecole'),'|',(o.get('titre') or '')[:50],'|',o.get('lien'),'|',o.get('prix'),o.get('devise') if o.get('prix') else '','|',int(bool(o.get('hors_offre'))),int(bool(o.get('info'))))

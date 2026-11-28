import json
p='projets/sailingmore/stages.json'
txt=open(p,encoding='utf-8').read()
d=json.loads(txt);L=d['offres'] if isinstance(d,dict) else d
n=0
for e in L:
    if not e.get('lat') and e.get('lieu')=='Tortola':
        e['lat']=18.4286; e['lon']=-64.6185; e['precision']='ville'; n+=1
out=json.dumps(d,indent=1,ensure_ascii=False)
if txt.endswith('\n'): out+='\n'
open(p,'w',encoding='utf-8').write(out)
print(n)

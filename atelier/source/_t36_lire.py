"""Lit (GET) les pages des offres sans lieu ; arrêt par école au premier 403."""
import json,re,html,time,urllib.request,urllib.error,os
d=json.load(open('projets/sailingmore/stages.json'))
M=[(i,o) for i,o in enumerate(d['offres']) if not o.get('lieu') and not o.get('hors_offre')]
os.makedirs('_t36_pages',exist_ok=True)
bloque=set()
for i,o in M:
    if o['ecole'] in bloque: print(i,'NON LU (403 deja)'); continue
    try:
        rq=urllib.request.Request(o['lien'],headers={'User-Agent':'Mozilla/5.0 (lecture; sailingmore)'})
        with urllib.request.urlopen(rq,timeout=20) as r: p=r.read(1500000).decode('utf-8','ignore'); final=r.geturl()
    except urllib.error.HTTPError as e:
        print(i,o['ecole'],'HTTP',e.code,o['lien'])
        if e.code==403: bloque.add(o['ecole'])
        continue
    except Exception as e: print(i,o['ecole'],'ERR',e); continue
    c=re.sub(r'<(script|style|svg|noscript)\b.*?</\1>',' ',p,flags=re.S|re.I)
    c=re.sub(r'<(nav|header|footer)\b.*?</\1>',' ',c,flags=re.S|re.I)
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',c)))
    open(f'_t36_pages/{i}.txt','w').write(final+'\n'+t)
    print(i,o['ecole'],'OK',len(t),final)
    time.sleep(1)

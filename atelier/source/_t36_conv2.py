import json,collections,time,urllib.request,urllib.parse
s=open('projets/sailingmore/stages.json').read()
print(repr(s[:300]))
O=json.loads(s)['offres']
print(sorted(collections.Counter((o.get('pays'),o.get('pays_nom'),o.get('region')) for o in O).items(),key=str))
for q in ['Paleros, Greece','Kiato, Greece','La Rochelle, France','Le Marin, Martinique','Valencia, Spain','Lido degli Estensi, Italy','Tromsø, Norway']:
    u='https://nominatim.openstreetmap.org/search?format=json&limit=1&q='+urllib.parse.quote(q)
    try:
        r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'generic-geocode-check/1.0'}),timeout=20))
        print(q,r[0]['lat'],r[0]['lon'],r[0]['display_name'])
    except Exception as e: print(q,e)
    time.sleep(1.2)

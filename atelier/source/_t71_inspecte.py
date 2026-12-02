import json, sqlite3
d = json.load(open('projets/sailingmore/bourses.json', encoding='utf-8'))
L = d if isinstance(d, list) else max((v for v in d.values() if isinstance(v, list)), key=len)
print(json.dumps(L[3], ensure_ascii=False, indent=1))
c = sqlite3.connect('projets/sailingmore/ports.sqlite')
for r in c.execute("select nom,pays,lat,lon from ports where abs(lat-37.8)<0.3 and abs(lon+9.72)<0.3 limit 10"):
    print(r)

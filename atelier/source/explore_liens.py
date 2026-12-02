import json, collections
R = "/opt/data/cache/claude-nuit/travail/projets/sailingmore/"
d = json.load(open(R + "regates.json"))
L = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list) and len(v) > 5)
m = [o for o in L if "manage2sail" in o.get("sources", [])]
w = [o for o in m if o.get("lien")]
print(len(m), len(w))
for o in w[:5]: print(o["nom"], o["debut"], o["lien"])
nm = {}
for o in w: nm.setdefault(o["nom"].strip().lower(), o["lien"])
print(sum(1 for o in m if not o.get("lien") and o["nom"].strip().lower() in nm))
print(collections.Counter(o["lien"].split("/")[2] for o in L if o.get("lien")).most_common(8))

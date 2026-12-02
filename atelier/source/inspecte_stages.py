import json, collections
R = "projets/sailingmore/"
s = json.load(open(R + "stages.json", encoding="utf-8"))
e = json.load(open(R + "ecoles.json", encoding="utf-8"))
def lst(d):
    return d if isinstance(d, list) else max((v for v in d.values() if isinstance(v, list)), key=len)
S, E = lst(s), lst(e)
print(type(s).__name__, len(S), type(e).__name__, len(E))
print(json.dumps(S[0], ensure_ascii=False)[:700])
print(json.dumps(E[0], ensure_ascii=False)[:700])
vide = lambda v: v is None or v == "" or v == []
print("sans lieu", sum(vide(x.get("lieu")) for x in S), "sans image", sum(vide(x.get("image")) for x in S))
for x in S:
    if vide(x.get("lieu")):
        print({k: x.get(k) for k in x if k in ("id", "ecole", "ecole_id", "slug", "titre", "url", "lieu", "ville", "region")})

"""Complete lieu et image manquants de stages.json.
lieu : lieu le plus frequent des autres offres de la meme ecole et du meme pays ; sinon region (pays) ; sinon vide.
image : image la plus frequente des autres offres de la meme ecole ; sinon laisse vide."""
import json
from collections import Counter
P = "projets/sailingmore/stages.json"
raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
key = None
if isinstance(d, dict):
    key = max((k for k, v in d.items() if isinstance(v, list)), key=lambda k: len(d[k]))
    L = d[key]
else:
    L = d
vide = lambda v: v is None or v == "" or v == []
lieux, imgs = {}, {}
for x in L:
    if not vide(x.get("lieu")):
        lieux.setdefault((x.get("ecole"), x.get("pays")), Counter())[x["lieu"]] += 1
    if not vide(x.get("image")):
        imgs.setdefault(x.get("ecole"), Counter())[(x["image"], x.get("image_src"))] += 1
nl = ni = 0
for x in L:
    if vide(x.get("lieu")):
        c = lieux.get((x.get("ecole"), x.get("pays")))
        v = c.most_common(1)[0][0] if c else (x.get("region") or x.get("pays_nom"))
        if v:
            x["lieu"] = v; nl += 1
    if vide(x.get("image")):
        c = imgs.get(x.get("ecole"))
        if c:
            (im, src), _ = c.most_common(1)[0]
            x["image"] = im
            if src: x["image_src"] = src
            ni += 1
json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2 if "\n  " in raw[:200] else None)
print("lieux remplis", nl, "images remplies", ni)

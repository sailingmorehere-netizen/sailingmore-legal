import json
from collections import Counter
import fiches_bateaux_import as I
d = json.loads(I.SOURCE.read_text())
base = [b for b in d["bateaux"] if b.get("origine") != "wikipedia-en"]
neuf = [x for x in (I.fiche(p)[0] for p in json.loads(I.CACHE.read_text())) if x]
print(Counter(b["constructeur"] for b in base))
for b in base:
    for n in neuf:
        if n["constructeur"][:4].lower().replace("é","e") == b["constructeur"][:4].lower().replace("é","e") and abs(n["loa_m"]-b["loa_m"]) < .12 and abs(n.get("beam_m",0)-b["beam_m"]) < .08:
            print(b["nom"], "~", n["nom"], n["loa_m"], n.get("beam_m"))
print(Counter(n["constructeur"] for n in neuf if any(k in n["constructeur"].lower() for k in ("bene","bénét","jeanneau","dufour","bavaria","hanse","elan","élan","x-yacht","x yacht","dehler","solaire","wauquiez"))))

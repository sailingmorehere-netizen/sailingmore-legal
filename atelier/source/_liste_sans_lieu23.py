import json
from pathlib import Path
r = Path(__file__).resolve().parent.parent
d = json.loads((r / "projets/sailingmore/stages.json").read_text(encoding="utf-8"))
L = d if isinstance(d, list) else next(d[k] for k in ("offres", "entrees") if k in d)
print(type(d).__name__, list(L[0].keys()))
for i, o in enumerate(L):
    if o.get("lieu") in (None, ""):
        print(i, json.dumps({k: v for k, v in o.items() if v not in (None, "", []) and k not in ("image",)}, ensure_ascii=False)[:600])

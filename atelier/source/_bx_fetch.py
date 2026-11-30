"""Relève (GET seul) les articles en.wikipedia portant l'infobox voilier. Cache : cache/bx-wiki/pages.json."""
import json, time, urllib.request, urllib.parse
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "cache" / "bx-wiki"
OUT.mkdir(parents=True, exist_ok=True)
API = "https://en.wikipedia.org/w/api.php"
def get(**p):
    u = API + "?" + urllib.parse.urlencode({**p, "format": "json", "formatversion": 2, "maxlag": 5})
    for essai in (1, 2):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "generic-research-client/1.0"}), timeout=60))
        except Exception as ex:
            if essai == 2: raise
            time.sleep(15)
titres, cont = [], {}
while True:
    d = get(action="query", list="embeddedin", eititle="Template:Infobox sailboat specifications", eilimit=500, einamespace=0, **cont)
    titres += [x["title"] for x in d["query"]["embeddedin"]]
    if "continue" not in d: break
    cont = d["continue"]
print(len(titres), "titres", flush=True)
pages = []
for i in range(0, len(titres), 50):
    cont = {}
    while True:
        d = get(action="query", prop="revisions", rvprop="content|ids|timestamp", rvslots="main", titles="|".join(titres[i:i+50]), **cont)
        for p in d["query"]["pages"]:
            if "revisions" in p:
                r = p["revisions"][0]
                pages.append({"titre": p["title"], "revid": r["revid"], "texte": r["slots"]["main"]["content"]})
        if "continue" not in d: break
        cont = d["continue"]
    time.sleep(0.5)
(OUT / "pages.json").write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
print(len(pages), "pages")

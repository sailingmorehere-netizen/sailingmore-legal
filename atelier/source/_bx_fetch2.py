"""Relève (GET seul, lente) les articles en.wikipedia à infobox voilier. Reprend le cache cache/bx-wiki/pages.json."""
import json, time, urllib.error, urllib.request, urllib.parse
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "cache" / "bx-wiki"
OUT.mkdir(parents=True, exist_ok=True)
API = "https://en.wikipedia.org/w/api.php"
t0 = time.time()
def get(**p):
    u = API + "?" + urllib.parse.urlencode({**p, "format": "json", "formatversion": 2})
    for essai in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "generic-research-client/1.0"}), timeout=60))
        except urllib.error.HTTPError as ex:
            if ex.code not in (429, 503) or essai == 4: raise
            att = min(int(ex.headers.get("Retry-After") or 30), 90) + 5 * essai
            print("429, attente", att, flush=True); time.sleep(att)
tf = OUT / "titres.json"
if tf.exists():
    titres = json.loads(tf.read_text())
else:
    titres, cont = [], {}
    while True:
        d = get(action="query", list="embeddedin", eititle="Template:Infobox sailboat specifications", eilimit=500, einamespace=0, **cont)
        titres += [x["title"] for x in d["query"]["embeddedin"]]
        if "continue" not in d: break
        cont = d["continue"]; time.sleep(3)
    tf.write_text(json.dumps(titres))
f = OUT / "pages.json"
pages = json.loads(f.read_text()) if f.exists() else []
deja = {p["titre"] for p in pages}
reste = [t for t in titres if t not in deja]
for i in range(0, len(reste), 50):
    if time.time() - t0 > 450: break
    cont = {}
    while True:
        d = get(action="query", prop="revisions", rvprop="content|ids|timestamp", rvslots="main", titles="|".join(reste[i:i+50]), **cont)
        for p in d["query"]["pages"]:
            if "revisions" in p:
                r = p["revisions"][0]
                pages.append({"titre": p["title"], "revid": r["revid"], "texte": r["slots"]["main"]["content"]})
        if "continue" not in d: break
        cont = d["continue"]; time.sleep(3)
    f.write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
    time.sleep(5)
print(len(pages), "pages sur", len(titres))

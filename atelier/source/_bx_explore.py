import json, urllib.request, urllib.parse
def get(base, **p):
    u = base + "?" + urllib.parse.urlencode({**p, "format": "json", "formatversion": 2})
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "generic-research-client/1.0"}), timeout=60)
    return json.load(r)
API = "https://en.wikipedia.org/w/api.php"
for t in ["Dufour 31", "Beneteau First 210", "Beneteau Oceanis 38"]:
    d = get(API, action="query", prop="revisions", rvprop="content|ids", rvslots="main", titles=t, redirects=1)
    for p in d["query"]["pages"]:
        print("=====", p["title"], p.get("missing"))
        if "revisions" in p:
            print(p["revisions"][0]["slots"]["main"]["content"][:2800])
for t in ["Template:Infobox sailboat specifications", "Template:Infobox sailboat"]:
    d = get(API, action="query", list="embeddedin", eititle=t, eilimit=500, einamespace=0)
    print(t, len(d["query"]["embeddedin"]), d.get("continue"))

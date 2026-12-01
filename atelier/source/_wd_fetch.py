"""Relève (GET seul) les modèles de voiliers de Wikidata (CC0) : longueur, largeur, tirant d'eau, masse, hauteur, constructeur.
Cache : cache/wikidata/items.json. Rejouable."""
import json, urllib.request, urllib.parse, time
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "cache" / "wikidata"
OUT.mkdir(parents=True, exist_ok=True)
PROPS = {"P2043": "length", "P2261": "beam", "P2049": "width", "P2262": "draft", "P2067": "mass", "P2048": "height",
         "P176": "manufacturer", "P287": "designer", "P571": "inception", "P2046": "area"}


def sparql(q):
    u = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"})
    for essai in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "generic-research-client/1.0", "Accept": "application/sparql-results+json"}), timeout=170))
        except Exception as ex:
            print("essai", essai, ex, flush=True); time.sleep(70)
    raise SystemExit("Wikidata injoignable")


# une ligne par (item, propriété, valeur, unité) : les valeurs quantité portent leur unité
q = """SELECT ?i ?il ?p ?v ?u ?ul WHERE {
 ?i wdt:P31/wdt:P279* wd:Q106179098 .
 VALUES ?pp { wd:P2043 wd:P2261 wd:P2049 wd:P2262 wd:P2067 wd:P2048 wd:P176 wd:P287 wd:P571 }
 ?pp wikibase:claim ?pc . ?pp wikibase:statementValue ?psv . ?pp wikibase:directClaim ?pd .
 OPTIONAL { ?i ?pc ?st . ?st ?psv ?node . ?node wikibase:quantityAmount ?v . ?node wikibase:quantityUnit ?u . }
 BIND(STRAFTER(STR(?pp), "entity/") AS ?p)
 OPTIONAL { ?i rdfs:label ?il FILTER(LANG(?il)='en') }
}"""
# requête plus simple et fiable, en deux temps
q1 = """SELECT ?i ?il ?pp ?v ?u WHERE {
 ?i wdt:P31/wdt:P279* wd:Q106179098 .
 VALUES (?pp ?pc ?psv) { (wd:P2043 p:P2043 psv:P2043) (wd:P2261 p:P2261 psv:P2261) (wd:P2049 p:P2049 psv:P2049)
   (wd:P2262 p:P2262 psv:P2262) (wd:P2067 p:P2067 psv:P2067) (wd:P2048 p:P2048 psv:P2048) }
 ?i ?pc ?st . ?st ?psv ?n . ?n wikibase:quantityAmount ?v . ?n wikibase:quantityUnit ?u .
 OPTIONAL { ?i rdfs:label ?il FILTER(LANG(?il)='en') }
}"""
q2 = """SELECT ?i ?pp ?x ?xl ?y WHERE {
 ?i wdt:P31/wdt:P279* wd:Q106179098 .
 { ?i wdt:P176 ?x . BIND("P176" AS ?pp) } UNION { ?i wdt:P287 ?x . BIND("P287" AS ?pp) }
 UNION { ?i wdt:P571 ?y . BIND("P571" AS ?pp) }
 OPTIONAL { ?x rdfs:label ?xl FILTER(LANG(?xl)='en') }
}"""
items = {}
for b in sparql(q1)["results"]["bindings"]:
    qid = b["i"]["value"].rsplit("/", 1)[1]
    it = items.setdefault(qid, {"nom": b.get("il", {}).get("value", ""), "q": {}, "rel": {}})
    p = b["pp"]["value"].rsplit("/", 1)[1]
    it["q"].setdefault(p, []).append([float(b["v"]["value"]), b["u"]["value"].rsplit("/", 1)[1]])
time.sleep(70)
for b in sparql(q2)["results"]["bindings"]:
    qid = b["i"]["value"].rsplit("/", 1)[1]
    if qid not in items:
        continue
    p = b["pp"]["value"]
    if p == "P571":
        items[qid]["rel"].setdefault(p, []).append(b["y"]["value"][:4])
    else:
        items[qid]["rel"].setdefault(p, []).append(b.get("xl", {}).get("value", ""))
(OUT / "items.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
print(len(items), "items avec au moins une cote")

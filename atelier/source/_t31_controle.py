"""Contrôles texte de la tâche 31 : lecture seule sur projets/sailingmore/site."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tete_page  # noqa: E402

SITE = tete_page.SITE
sm = (SITE / "sitemap.xml").read_text(encoding="utf-8")
locs = set(re.findall(r"<loc>([^<]+)</loc>", sm))
pages = tete_page.pages_indexables(SITE)
peu, sans_canon, hors = [], [], []
for p in pages:
    h = (SITE / p).read_text(encoding="utf-8")
    n = len(re.findall(r'<link[^>]+hreflang=', h))
    if n < 7:
        peu.append((p, n))
    c = re.search(r'<link rel="canonical" href="([^"]+)"', h)
    if not c:
        sans_canon.append(p)
    if f"{tete_page.URL}/{tete_page.chemin_url(p)}" not in locs:
        hors.append(p)
print("pages multilingues indexables :", len(pages))
print("moins de 7 hreflang :", len(peu), peu[:10])
print("sans canonical :", len(sans_canon), sans_canon[:10])
print("absentes du sitemap :", len(hors), hors[:10])
# toutes les pages de la racine
racine = [f for f in SITE.glob("*.html") if not f.name.startswith("_")]
noindex, indexables = [], []
for f in racine:
    h = f.read_text(encoding="utf-8", errors="ignore")
    (noindex if tete_page._NOINDEX.search(h) else indexables).append((f.name, h))
sc = [n for n, h in indexables if 'rel="canonical"' not in h]
hs = [n for n, h in indexables if n != "404.html" and f"{tete_page.URL}/{'' if n == 'index.html' else n}" not in locs]
nh = [n for n, h in noindex if re.search(r'<link[^>]+hreflang=', h)]
ns = [n for n, h in noindex if f"{tete_page.URL}/{n}" in locs]
print("racine : indexables", len(indexables), "noindex", len(noindex))
print("racine indexables sans canonical :", len(sc), sc[:15])
print("racine indexables hors sitemap :", len(hs), hs[:15])
print("noindex avec hreflang :", len(nh), nh[:15])
print("noindex au sitemap :", len(ns), ns[:15])
print("adresses au sitemap :", len(locs))

#!/usr/bin/env python3
"""Contrôle en lecture seule des fiches bateaux : sitemap, sommaire, liens, maillage, images, idempotence des blocs."""
import re, sys, xml.etree.ElementTree as ET
from collections import Counter
import fiches_bateaux as F

S = F.SITE
pub, att = F.charger()
pb = []
sm = (S / "sitemap-bateaux.xml").read_text(encoding="utf-8")
ET.fromstring(sm)
locs = re.findall(r"<loc>([^<]+)</loc>", sm)
if sorted(locs) != sorted(f"{F.URL}/bateaux/{b['slug']}.html" for b in pub):
    pb.append("sitemap ≠ fiches publiées")
if len({b["slug"] for b in pub}) != len(pub):
    pb.append("slug en double")
index = (S / "bateaux/index.html").read_text(encoding="utf-8")
liens, casses, poids, images = Counter(), set(), [], 0
for b in pub:
    f = S / "bateaux" / f"{b['slug']}.html"
    t = f.read_text(encoding="utf-8")
    poids.append(len(t.encode()))
    if f'href="{b["slug"]}.html"' not in index:
        pb.append("absente du sommaire " + b["slug"])
    utile = t.split("</h1>", 1)[1].split("<hr>", 1)[0]
    utile = re.sub(r"<figure>.*?</figure>|<table>.*?</table>", "", utile, flags=re.S)
    liens[len(re.findall(r'<a href="', utile))] += 1
    for h in re.findall(r'(?:href|src)="(?!https?:|/js/)([^"#]+)"', t):
        cible = (f.parent / h).resolve()
        if not (cible / "index.html" if cible.is_dir() else cible).exists():
            casses.add(h)
    images += t.count("<figure>")
    if re.search(r"\{\{|\[\[|None", t.split("<h2>Cotes</h2>")[0]):
        pb.append("résidu de balisage dans le texte " + b["slug"])
if casses:
    pb.append(f"liens cassés : {sorted(casses)[:10]}")
if any(k < 3 or k > 8 for k in liens):
    pb.append("maillage hors 3–8")
entree = (S / "bateaux.html").read_text(encoding="utf-8")
print("publiées", len(pub), "| attente", len(att), "| <loc>", len(locs), "| photos affichées", images)
print("liens contextuels par fiche :", dict(sorted(liens.items())))
print("poids fiche max / moyen (octets) :", max(poids), sum(poids) // len(poids))
print("bateaux.html → bateaux/ :", entree.count('class="fb-lien"'), "| sitemap.xml a /bateaux/ :",
      f"<loc>{F.URL}/bateaux/</loc>" in (S / "sitemap.xml").read_text(encoding="utf-8"))
if entree.count('class="fb-lien"') != 1:
    pb.append("lien d'entrée absent ou en double")
for p in pb[:30]:
    print("ÉCHEC ·", p)
print("OK" if not pb else f"{len(pb)} problème(s)")
sys.exit(bool(pb))

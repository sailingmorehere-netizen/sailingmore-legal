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
liens, maillage, casses, poids, images = Counter(), Counter(), set(), [], 0
for b in pub:
    f = S / "bateaux" / f"{b['slug']}.html"
    t = f.read_text(encoding="utf-8")
    poids.append(len(t.encode()))
    if f'href="{b["slug"]}.html"' not in index:
        pb.append("absente du sommaire " + b["slug"])
    # liens du texte comptés seuls ; le maillage de fin de page se compte à part
    corps = re.sub(r"<figure>.*?</figure>", "", t.split("</h1>", 1)[1].split("<h2>Cotes</h2>", 1)[0], flags=re.S)
    liens[len(re.findall(r'<a href="', corps))] += 1
    suite = "".join(re.findall(r"<h2>(?:Même chantier|Tailles voisines)</h2><ul>(.*?)</ul>", t, re.S))
    cibles = set(re.findall(r'<a href="([^"]+)"', suite)) - {f"{b['slug']}.html"}
    maillage[len(cibles)] += 1
    for bloc in re.findall(r"<h2>Écarts entre les sources</h2><ul>(.*?)</ul>", t, re.S):
        if re.search(r"[{}]|\b(?:%s)\b" % "|".join(c for c in F.CHAMPS if "_" in c), bloc):
            pb.append("clé de données ou JSON dans les écarts " + b["slug"])
    for h in re.findall(r'(?:href|src)="(?!https?:|/|mailto:|data:)([^"#?]+)"', t.split('<script type="application/json" id="i18n">')[0]):
        cible = (f.parent / h).resolve()
        if not (cible / "index.html" if cible.is_dir() else cible).exists():
            casses.add(h)
    images += t.count("<figure>")
    if re.search(r"\{\{|\[\[|None", t.split('id="fiche"', 1)[1].split("<h2>Cotes</h2>")[0]):
        pb.append("résidu de balisage dans le texte " + b["slug"])
if casses:
    pb.append(f"liens cassés : {sorted(casses)[:10]}")
if any(k < 2 or k > 8 for k in liens):
    pb.append("liens du texte hors 2–8")
attendu = min(F.MAILLAGE, len(pub) - 1)
if set(maillage) != {attendu}:
    pb.append(f"maillage différent de {attendu} bateaux")
entree = (S / "bateaux.html").read_text(encoding="utf-8")
print("publiées", len(pub), "| attente", len(att), "| <loc>", len(locs), "| photos affichées", images)
print("liens du texte par fiche :", dict(sorted(liens.items())), "| bateaux au maillage :", dict(maillage))
print("poids fiche max / moyen (octets) :", max(poids), sum(poids) // len(poids))
print("bateaux.html → bateaux/ :", entree.count('class="fb-lien"'), "| sitemap.xml a /bateaux/ :",
      f"<loc>{F.URL}/bateaux/</loc>" in (S / "sitemap.xml").read_text(encoding="utf-8"))
if entree.count('class="fb-lien"') != 1:
    pb.append("lien d'entrée absent ou en double")
for p in pb[:30]:
    print("ÉCHEC ·", p)
print("OK" if not pb else f"{len(pb)} problème(s)")
sys.exit(bool(pb))

#!/usr/bin/env python3
"""Contrôle des 30 pages des glisses (tâche 37) : compilation, h1, chapitres, exercices, hreflang, JSON-LD, liens, sitemap, famille."""
import json
import py_compile
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
for f in ("cours_glisse", "decoupe_cours", "cours_glisse_kite", "cours_glisse_wingfoil", "cours_glisse_paddle",
          "cours_glisse_planche", "cours_glisse_pumpfoil"):
    py_compile.compile(str(Path(__file__).resolve().parent / f"{f}.py"), doraise=True)
import cours_glisse as G  # noqa: E402

G.charger()
G.verifier_glisse()
S = G.SITE
fautes = []
for d in G.DISCIPLINES:
    n = len(G.CHAPITRES[d])
    for l in G.LANGUES:
        p = S / G.fichier(d, l)
        if not p.exists():
            fautes.append(f"absent {p.name}")
            continue
        h = p.read_text(encoding="utf-8")
        if h.count("<h1>") != 1:
            fautes.append(f"{p.name} : {h.count('<h1>')} h1")
        if h.count('<section class="chap"') != n or h.count('<div class="exo">') != n or h.count("<details>") != n:
            fautes.append(f"{p.name} : chapitres/exercices {h.count('<section class=\"chap\"')}/{h.count('<div class=\"exo\">')} pour {n}")
        if f'<html lang="{l}"' not in h:
            fautes.append(f"{p.name} : lang")
        if h.count('hreflang="') != 7:
            fautes.append(f"{p.name} : hreflang {h.count('hreflang=\"')}")
        if f'<link rel="canonical" href="{G.BASE}{p.name}">' not in h:
            fautes.append(f"{p.name} : canonical")
        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
        json.loads(m.group(1))
        if l != "fr" and re.search(r"<h3>Exercice</h3>|<summary>Correction</summary>", h):
            fautes.append(f"{p.name} : français sous étiquette {l}")
        for href in set(re.findall(r'href="([^"#]+\.html)(?:#[^"]*)?"', h[h.find('<div class="page">'):])):
            if not (S / href).exists():
                fautes.append(f"{p.name} : lien mort {href}")
sm = (S / "sitemap.xml").read_text(encoding="utf-8")
for d in G.DISCIPLINES:
    for l in G.LANGUES:
        if sm.count(f"<loc>{G.BASE}{G.fichier(d, l)}</loc>") != 1:
            fautes.append(f"sitemap : {G.fichier(d, l)} {sm.count(G.fichier(d, l))}x")
for l in G.LANGUES:
    t = (S / G.index_page(l)).read_text(encoding="utf-8")
    if t.count("<!--glisse-debut-->") != 1 or t.count('class="case" href="cours-') < 5:
        fautes.append(f"{G.index_page(l)} : famille absente")
print("FAUTES :", fautes if fautes else "aucune")
sys.exit(1 if fautes else 0)

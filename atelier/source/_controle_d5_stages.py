#!/usr/bin/env python3
"""Avant écriture : la passe D5 des stages ne perd ni donnée, ni lien, ni ligne, ni script de données."""
import re
import sys
from collections import Counter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import peau_d5_stages as p  # noqa: E402


def contenu(h):
    m = re.search(r"<main\b.*?</main>", h, re.S)
    zone = m[0] if m else h[h.find("<body"):]
    zone = re.sub(r'<section class="qs" id="qs"[^>]*></section>', "", zone)
    zone = re.sub(r"<(style|script|svg|header|footer|nav)\b.*?</\1>|<!--.*?-->", " ", zone, flags=re.S)
    texte = " ".join(re.sub(r"<[^>]+>", " ", zone).split())
    if not m:      # sans <main> : la barre, le pied et le © changent, on ne compare que les lignes
        texte = ""
    donnees = re.findall(r'<script[^>]*(?:json|data-decoupe)[^>]*>.*?</script>', h, re.S)
    return texte, donnees, Counter(re.findall(r"<(tr|li|article|h[1-3])\b", zone))


ecarts = 0
for f in p.pages():
    a = f.read_text(encoding="utf-8")
    b = p.habiller(a, f.name)
    x, y = contenu(a), contenu(b)
    bad = [n for n, i in (("texte", 0), ("données", 1), ("lignes", 2)) if x[i] != y[i]]
    liens_a = Counter(re.findall(r'<a\b[^>]*href="(https?://[^"]+)"', a))
    liens_b = Counter(re.findall(r'<a\b[^>]*href="(https?://[^"]+)"', b))
    if liens_a - liens_b:
        bad.append("liens " + str(list(liens_a - liens_b)[:3]))
    if p.habiller(b, f.name) != b:
        bad.append("pas idempotente")
    if bad:
        ecarts += 1
        if ecarts < 12:
            print(f.name, bad, x[2] - y[2], y[2] - x[2])
print(len(p.pages()), "pages,", ecarts, "avec écart")
s = (p.tete_page.SITE / "stages.html").read_text(encoding="utf-8")
b = p.habiller(s, "stages.html")
i = b.find("<main")
print(b[i:i + 260])
print("octets stages.html", len(s.encode()), "->", len(b.encode()))

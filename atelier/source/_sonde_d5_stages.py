#!/usr/bin/env python3
"""Sonde de lecture (famille stages) : début du <main> et classes employées."""
import re
import sys
from pathlib import Path

S = Path(__file__).resolve().parents[1] / "projets/sailingmore/site"
for n in (sys.argv[1:] or ["stages.html", "ecole-glenans.html", "ecoles.html", "comparatif-stages.html",
                            "team-building.html", "comparatif-team-building.html", "references.html"]):
    h = (S / n).read_text(encoding="utf-8")
    corps = h[h.find("<body"):]
    corps = re.sub(r"<(script|style|svg)\b.*?</\1>", "", corps, flags=re.S)
    i = corps.find("<main")
    print("=====", n, len(h), "main@", i)
    print(re.sub(r"\s+", " ", corps[i:i + 900]))
    c = {}
    for m in re.finditer(r'class="([^"]+)"', corps[i:]):
        for x in m[1].split():
            c[x] = c.get(x, 0) + 1
    print(sorted(c, key=c.get, reverse=True)[:40])

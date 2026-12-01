#!/usr/bin/env python3
"""Tâche 27 : contenu des 54 pages (mots, paragraphes, exercice, liens locaux, sitemap), miroir de sortie, en-têtes en ligne."""
import pathlib
import re
import urllib.error
import urllib.request

R = pathlib.Path(__file__).resolve().parent.parent
S = R / "projets/sailingmore/site"
SUF = ("", "-en", "-de", "-it", "-es", "-pt")
GLISSES = ["cours-" + d for d in ("kite", "wingfoil", "paddle", "planche", "pumpfoil")]
METEO = ["cours-la-meteo-" + d for d in ("du-lac", "cotiere", "du-large", "de-regate")]
noms = [b + s + ".html" for b in METEO + GLISSES for s in SUF]

print("présentes", sum((S / n).exists() for n in noms), "/", len(noms))
morts, mots = set(), {}
for n in noms:
    h = (S / n).read_text(encoding="utf-8")
    corps = " ".join(re.findall(r'<p id="p-[^"]*">(.*?)</p>', h, re.S))
    mots[n] = len(re.sub(r"<[^>]+>", " ", corps).split())
    if not re.search(r'class="exo[ "]', h) or "<details" not in h:
        print("sans exercice corrigé :", n)
    for c in re.findall(r'(?:href|src)="([^"#?:]+\.(?:html|js|svg|webp|png))', h):
        if not (S / c.lstrip("/")).exists():
            morts.add((n, c))
for b in METEO + GLISSES:
    print(b, "mots par langue (fr en de it es pt) :", [mots[b + s + ".html"] for s in SUF])
print("liens locaux morts dans ces pages :", sorted(morts))

for lieu, d in (("copie", S), ("miroir cache/rhum/site", R / "cache/rhum/site")):
    sm = (d / "sitemap.xml").read_text(encoding="utf-8") if (d / "sitemap.xml").exists() else ""
    print(lieu, "| pages", sum((d / n).exists() for n in noms), "| au sitemap", sum(f"/{n}<" in sm for n in noms))


def lire(u):
    try:
        with urllib.request.urlopen(u, timeout=20) as r:
            return r.status, r.headers, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers, ""


for n in ("cours.html", "sitemap.xml"):
    code, tetes, texte = lire("https://sailingmore.fr/" + n)
    print("en ligne", n, code, "modifié :", tetes.get("Last-Modified"), "| X-Robots :", tetes.get("X-Robots-Tag"),
          "| pages des 54 citées :", sum(x in texte for x in noms))

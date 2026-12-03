"""Tâche 50 — compare le sitemap en ligne à celui de la copie. Lecture seule."""
import re
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
SITE = ICI / "projets/sailingmore/site"
loc = lambda t: set(re.findall(r"<loc>([^<]+)</loc>", t))
with urllib.request.urlopen("https://sailingmore.fr/sitemap.xml", timeout=30) as r:
    live = loc(r.read().decode())
    print("sitemap en ligne :", len(live), r.headers.get("last-modified"))
ici = loc((SITE / "sitemap.xml").read_text(encoding="utf-8"))
print("sitemap de la copie :", len(ici))
print("dans la copie seulement :", len(ici - live), sorted(ici - live)[:12])
print("en ligne seulement :", len(live - ici), sorted(live - ici)[:12])
for g in (ICI / ".gitignore", ICI / "projets/.gitignore", SITE / ".gitignore", SITE / ".htaccess"):
    if g.exists():
        print(g.relative_to(ICI), [l for l in g.read_text(errors="replace").splitlines() if "lib" in l.lower()])

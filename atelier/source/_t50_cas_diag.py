"""Tâche 50 — diagnostic : écart disque/générateur, setTimeout, chemin de publication. Lecture seule."""
import difflib
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ICI / "scripts"))
import cas_page  # noqa: E402

h = (ICI / "projets/sailingmore/site/library/race-situations/index.html").read_text(encoding="utf-8")
g = cas_page.page(cas_page.charger())
for m in re.finditer(r"setTimeout|setInterval|hcours", h):
    print("MOT", m.group(0), "|", h[max(0, m.start() - 200):m.end() + 80].replace("\n", " "))
cut = lambda s: s.replace(">", ">\n").splitlines()
d = list(difflib.unified_diff(cut(g), cut(h), "generateur", "disque", n=0, lineterm=""))
print("lignes d'écart", len(d), len(g), len(h))
for x in d[:60]:
    print(x[:220])
for f in ("publier_atelier.py", "publier_claude.py", "accueil_site.py", "sitemap_site.py"):
    p = ICI / "scripts" / f
    if not p.exists():
        print("ABSENT", f)
        continue
    for i, l in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if re.search(r"fichiers_a_publier|library|rglob|glob\(\"\*|\.parent\.mkdir|race-situations|cas_page", l):
            print(f"{f}:{i}: {l.strip()[:170]}")

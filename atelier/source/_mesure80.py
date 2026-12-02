# Mesure tâche 80 (02/12/2026) : pages sans bandeau, pages avec tête multilingue, par famille.
import os, sys
from collections import Counter
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "projets", "sailingmore", "site")
tot, sans, ml = Counter(), Counter(), Counter()
exemples = {}
for racine, _, fichiers in os.walk(SITE):
    for f in fichiers:
        if not f.endswith(".html"):
            continue
        p = os.path.join(racine, f)
        rel = os.path.relpath(p, SITE)
        fam = rel.split(os.sep)[0] if os.sep in rel else "racine"
        t = open(p, encoding="utf-8", errors="replace").read()
        tot[fam] += 1
        if t.count('<p class="avis-construction"') > 1:
            print("DOUBLON bandeau", rel)
        if "avis-construction" not in t:
            sans[fam] += 1
            exemples.setdefault(fam, []).append(rel)
        if 'hreflang="en"' in t and ('data-lang="en"' in t or 'langue-sel' in t or 'id="langues"' in t):
            ml[fam] += 1
print(f"{'famille':14}{'pages':>8}{'sans bandeau':>14}{'tête multilingue':>18}")
for fam in sorted(tot):
    print(f"{fam:14}{tot[fam]:>8}{sans[fam]:>14}{ml[fam]:>18}")
print("TOTAL", sum(tot.values()), sum(sans.values()), sum(ml.values()))
for fam, l in exemples.items():
    print(fam, len(l))
    for rel in l:
        t = open(os.path.join(SITE, rel), encoding="utf-8", errors="replace").read()
        print("   ", rel, len(t), "noindex" if "noindex" in t else "")

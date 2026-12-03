"""Tâche 85 : la couche de langue tient-elle sur les pages basculées (échantillon, en mémoire) ?"""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import peau_d5_ports as D5  # noqa: E402
import ports_i18n as I  # noqa: E402

SITE = D5.tete_page.SITE
vues = D5.pages(SITE)
lot = vues[::70] + [SITE / r for r in ("ports.html", "ports/index.html", "ports/escale.html",
                                        "ports/a-r-s-maestrale-e-bora-italie-11511.html",
                                        "ports/aci-marina-dubrovnik-croatie-5042.html")]
compte = collections.Counter()
nouveaux = collections.Counter()
for f in lot:
    rel = f.relative_to(SITE).as_posix()
    t = f.read_text(encoding="utf-8")
    d = D5.habiller(t, rel)
    reposee = I.poser(d, rel)
    compte["pages"] += 1
    compte["repose idempotente"] += I.poser(reposee, rel) == reposee
    compte["repose = habillage"] += reposee == d
    compte["style rouge après repose"] += "e23a3e" in reposee.lower()
    compte["barre avant bandeau"] += 0 <= reposee.find('<header class="entete">') < reposee.find("avis-construction\" role")
    if rel != "ports.html" and reposee != d:
        compte["différentes " + rel[:6]] += 1
    for lg in I.LG:
        # ports.html n'a pas de couche de langue dans la copie : on compare après pose sur l'ancienne page
        avant = set(I.controle(I.poser(t, rel) if rel == "ports.html" else t, rel, lg))
        for trou in set(I.controle(reposee, rel, lg)) - avant:
            nouveaux[(lg, trou)] += 1
print(dict(compte))
print("trous de langue apportés par la bascule :", sum(nouveaux.values()))
for k, n in nouveaux.most_common(15):
    print("  ", n, k)
ex = next((f for f in lot if (lambda t, r: I.poser(D5.habiller(t, r), r) != D5.habiller(t, r))(f.read_text(encoding="utf-8"), f.relative_to(SITE).as_posix())
           and f.name != "ports.html"), None)
if ex:
    rel = ex.relative_to(SITE).as_posix()
    a = D5.habiller(ex.read_text(encoding="utf-8"), rel)
    b = I.poser(a, rel)
    i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
    print(rel, len(a), len(b), "\n A:", repr(a[i - 100:i + 160]), "\n B:", repr(b[i - 100:i + 160]))

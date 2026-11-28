"""Applique la grille v7 aux annonceurs.html DE LA COPIE (le générateur accueil_site.py
ne tourne pas dans la copie : cache/rhum/citations-marins.json manque). Même résultat que
le générateur après modification de site_blocks.PACKS / marque.FORMULES."""
import re
from pathlib import Path
racine = Path(__file__).resolve().parent.parent
for f in (racine / "projets/sailingmore/site/annonceurs.html",
          racine / "cache/rhum/site/annonceurs.html"):
    if not f.exists():
        print("absent", f); continue
    t = f.read_text(encoding="utf-8")
    n0 = t
    for a, b in (('tarif-prix">440 €', 'tarif-prix">150 €'), ('tarif-prix">890 €', 'tarif-prix">605 €'),
                 ('tarif-prix">1 390 €', 'tarif-prix">790 €'), ('tarif-prix">3 900 €', 'tarif-prix">1 800 €'),
                 ('tarif-prix">6 000 €', 'tarif-prix">5 400 €')):
        t = t.replace(a, b)
    # plages « 440 … 3 900 » (fr, en, de, it, es, pt), avec ou sans € devant
    t, n = re.subn(r'(€?)440(\s*(?:€\s*)?(?:à|a|to|bis|–|-)\s*)(€?)3[ ,  ]900',
                   lambda m: f"{m.group(1)}150{m.group(2)}{m.group(3)}" + ("1,800" if "," in m.group(0) else "1 800"), t)
    # le détail « une parution en plus » (150 €/200 €) reste inchangé : voir RAPPORT.md
    f.write_text(t, encoding="utf-8")
    print(f, "plages:", n, "changé:", t != n0)

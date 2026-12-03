import re

import peau_d5_divers as D
import tete_page

S = tete_page.SITE
for f in sorted({f for m in D.MOTIFS for f in S.glob(m)}):
    t = f.read_text(encoding="utf-8")
    corps = D._SCRIPT.sub("", t[t.find("<body"):])
    styles = [s for s in re.findall(r'style="([^"]*)"', corps) if s != "display:none"]
    feuilles = [x for x in re.findall(r"<style\b[^>]*>", t)]
    rel = [u for u in re.findall(r'(?:src|href)="([^"]+)"', t) if not re.match(r"(https?:|/|#|data:|mailto:)", u)]
    nom = f.name
    print(nom, "| style=", styles[:3], "| feuilles", feuilles, "| relatifs 404:" if nom == "404.html" else "", rel if nom == "404.html" else "")
    if nom.startswith("2026-11-29"):
        manquants = [u for u in rel if not u.startswith("#") and not (f.parent / u.split("#")[0]).exists()]
        print("  liens relatifs sans fichier :", manquants)

"""Compare (puis écrit avec --ecrire) la sortie de bateaux_page.page() à la page en place."""
import difflib, re, sys
import bateaux_page as B
mots, ancres, mises = B.construire()
neuf = B.page(mots, mises)
f = B.SITE / "bateaux.html"
vieux = f.read_text(encoding="utf-8")
coupe = lambda s: re.sub(r">", ">\n", s).splitlines()
d = [l for l in difflib.unified_diff(coupe(vieux), coupe(neuf), lineterm="", n=0)]
print(len(vieux), len(neuf), len(d), "lignes de diff")
for l in d[:40]:
    print(l[:200])
if "--ecrire" in sys.argv:
    f.write_text(neuf, encoding="utf-8")

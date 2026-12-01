#!/usr/bin/env python3
"""Tâche 27 : essai des deux filets (glisses, météo) sur une copie des pages de cours, sans les pages cibles."""
import ast
import py_compile
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
SITE = RACINE / "projets/sailingmore/site"
ESSAI = RACINE / "sortie-test/n27-filet"
CIBLE = re.compile(r"cours-(?:kite|wingfoil|paddle|planche|pumpfoil|la-meteo-(?:du-lac|cotiere|du-large|de-regate))(?:-[a-z]{2})?\.html")

source = ICI / "accueil_site.py"
py_compile.compile(str(source), cfile=str(RACINE / "sortie-test/n27-accueil.pyc"), doraise=True)
fns = [n for n in ast.parse(source.read_text(encoding="utf-8")).body
       if getattr(n, "name", "") in ("retirer_glisses_sans_pages", "retirer_meteo_sans_pages")]
env = {"re": re, "Path": Path}
exec(compile(ast.Module(fns, []), "filets", "exec"), env)

ESSAI.mkdir(parents=True, exist_ok=True)
pages = [f for f in SITE.glob("cours*.html") if not CIBLE.fullmatch(f.name)]
for f in pages:
    (ESSAI / f.name).write_bytes(f.read_bytes())
for nom in ("retirer_glisses_sans_pages", "retirer_meteo_sans_pages"):
    print(nom, "1er passage :", env[nom](ESSAI), "· 2e :", env[nom](ESSAI))

restes, balises = [], []
for f in pages:
    apres, avant = (ESSAI / f.name).read_text(encoding="utf-8"), f.read_text(encoding="utf-8")
    # liens visibles seulement (<a>) : les hreflang et le JSON-LD ne sont pas des liens à cliquer
    restes += [(f.name, c) for c in re.findall(r'<a\b[^>]*href="([^"#]+\.html)', apres) if CIBLE.fullmatch(c)]
    for t in ("a", "li", "div", "span", "nav", "ol"):
        ouv = lambda s: len(re.findall(rf"<{t}[\s>]", s)) - s.count(f"</{t}>")
        if ouv(apres) != ouv(avant):
            balises.append((f.name, t))
print("pages essayées :", len(pages), "| liens restants :", restes[:10], "| balises déséquilibrées :", balises[:10])

# pages cibles présentes (site de la copie) : aucune page ne doit être à retoucher
manque = {c for f in SITE.glob("cours*.html") for c in re.findall(r'<a\b[^>]*href="([^"#]+\.html)', f.read_text(encoding="utf-8"))
          if CIBLE.fullmatch(c) and not (SITE / c).exists()}
print("cibles absentes dans le site de la copie :", manque or "aucune")

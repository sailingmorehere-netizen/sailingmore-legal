#!/usr/bin/env python3
"""Essai du filet de la tâche 24, sur des copies des sommaires (le site de la copie n'est pas modifié)."""
import ast
import py_compile
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
SITE = RACINE / "projets/sailingmore/site"
ESSAI = RACINE / "sortie-test/n24-filet"

src = (ICI / "accueil_site.py").read_text(encoding="utf-8")
py_compile.compile(str(ICI / "accueil_site.py"), doraise=True)
assert re.search(r"^import [^\n]*\bre\b|^import re$", src, re.M), "import re absent"
fn = next(n for n in ast.parse(src).body if getattr(n, "name", "") == "retirer_glisses_sans_pages")
env = {"re": re, "Path": Path}
exec(compile(ast.Module([fn], []), "filet", "exec"), env)
filet = env["retirer_glisses_sans_pages"]

noms = ["cours%s.html" % s for s in ("", "-en", "-de", "-it", "-es", "-pt")]
ESSAI.mkdir(parents=True, exist_ok=True)
for n in noms:
    (ESSAI / n).write_bytes((SITE / n).read_bytes())

# 1. pages absentes : les six blocs partent, rien d'autre ; 2. second passage : rien
print("pages absentes, 1er passage :", filet(ESSAI), "· 2e :", filet(ESSAI))
for n in noms:
    avant, apres = (SITE / n).read_text(encoding="utf-8"), (ESSAI / n).read_text(encoding="utf-8")
    assert apres == re.sub(r"<!--glisse-debut-->.*?<!--glisse-fin-->", "", avant, flags=re.S), n
    assert not re.search(r'href="cours-(kite|wingfoil|paddle|planche|pumpfoil)(-[a-z]{2})?\.html', apres.split("<body")[1]), n
    t0, t1 = len(avant.encode()), len(apres.encode())
    print(f"{n} : {t0} -> {t1} octets (-{100 * (t0 - t1) / t0:.1f} %)")

# 3. pages présentes (site de la copie) : aucun retrait attendu, vérifié sans écrire
manque = [(n, c) for n in noms
          for b in re.findall(r"<!--glisse-debut-->.*?<!--glisse-fin-->", (SITE / n).read_text(encoding="utf-8"), re.S)
          for c in re.findall(r'href="([^"#]+\.html)', b) if not (SITE / c).exists()]
print("cibles absentes dans le site de la copie :", manque or "aucune")

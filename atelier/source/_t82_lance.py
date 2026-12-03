"""Tâche 82 : écrit la bourse aux équipiers dans la copie, et l'aperçu de son état vide (non publié)."""
import os
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
os.environ["SITE_ROOT"] = str(RACINE)
sys.path.insert(0, str(RACINE / "scripts"))

import bourses_page  # noqa: E402
import copyright_site  # noqa: E402

SITE = RACINE / "projets/sailingmore/site"
print("groupes :", bourses_page.ecrire_page(SITE))
page = SITE / bourses_page.PAGE
# La passe © de la construction, sur ce seul fichier.
page.write_text(copyright_site._page(page.read_text(encoding="utf-8")), encoding="utf-8")

apercu = RACINE / "claude/apercus/bourse-equipiers-etat-vide.html"
apercu.parent.mkdir(parents=True, exist_ok=True)
apercu.write_text(bourses_page.construire(groupes=[]).replace(
    "<head>", '<head><meta name="robots" content="noindex">', 1), encoding="utf-8")

for f in (page, apercu):
    t = f.read_text(encoding="utf-8")
    print(f.name, len(t), "octets approx")
    print("  couleurs :", sorted(set(c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b", t))))
    print("  lignes tableau :", t.count('<td class="nb">'), "| repères carte :", len(re.findall(r'class="pt-b', t)),
          "| canonical :", t.count('rel="canonical"'), "| hreflang :", t.count("hreflang="),
          "| h1 :", t.count("<h1"), "| bloc vide :", t.count('<div class="vide">'))
    cles = set(re.findall(r'data-ta?="([a-z_]+)"', t.split("<script>window.SM_PAGE_UI")[0]))
    for l, d in bourses_page.UI.items():
        assert not cles - set(d), (l, cles - set(d))
        assert set(d) == set(bourses_page.UI["fr"]), l
print("clés de traduction : complètes en", ", ".join(bourses_page.UI))

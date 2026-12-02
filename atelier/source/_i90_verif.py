"""Tâche 90 : compare ce que pavillons_cours produit à ce que les pages figées contiennent."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cours_page  # noqa: E402
import pavillons_cours as pc  # noqa: E402

SITE = pc.SITE
STEM = {"pavillons": "cours-les-pavillons-de-la-navigation", "signaux_course": "cours-les-pavillons-de-course",
        "vhf": "cours-la-vhf-usage-et-canaux"}
mauvais = 0
for lang in cours_page.LANGUES:
    for cid, stem in STEM.items():
        s = (SITE / (stem + ("" if lang == "fr" else f"-{lang}") + ".html")).read_text(encoding="utf-8")
        b = pc.bloc(cid, lang)
        ok_bloc = b in s
        ps = cours_page.TEXTES[lang]["ch"][cid]["p"]
        ko_p = [i for i, p in enumerate(ps, 1) if f'<p id="p-{cid}-{lang}-{i}">{cours_page._txt(p)}</p>' not in s]
        q = cours_page.TEXTES[lang]["ch"][cid]
        ok_q = f"<p>{cours_page._txt(q['q'])}</p>" in s and f"<p>{cours_page._txt(q['a'])}</p>" in s
        if not (ok_bloc and not ko_p and ok_q):
            mauvais += 1
        print(lang, cid, "bloc", ok_bloc, "paragraphes ko", ko_p, "exo", ok_q)

# les fiches : le corps de chaque page doit être identique à la page figée
import site_blocks  # noqa: E402

fiches = pc.donnees()["fiches"]
ent = site_blocks.entete_site("cours.html", ["fr"])
ko = []
for i, f in enumerate(fiches):
    neuf = pc._page(f, fiches[i - 1] if i else None, fiches[i + 1] if i + 1 < len(fiches) else None, "", ent)
    corps_neuf = neuf[neuf.index('<div class="page">'):neuf.index("</body>")].strip()
    vieux = (SITE / f"pavillon-{f['id']}.html").read_text(encoding="utf-8")
    corps_vieux = re.sub(r"\s+$", "", vieux[vieux.index('<div class="page">'):vieux.index("<!--cr-debut-->")])
    corps_vieux = re.sub(r"\n{2,}", "\n", corps_vieux).strip()
    if corps_neuf != corps_vieux:
        ko.append(f["id"])
        if len(ko) == 1:
            n = next(k for k in range(min(len(corps_neuf), len(corps_vieux))) if corps_neuf[k] != corps_vieux[k])
            print("premier écart", f["id"], repr(corps_neuf[n - 60:n + 80]), "|", repr(corps_vieux[n - 60:n + 80]))
print("fiches différentes :", ko)
print("chapitres mauvais :", mauvais)

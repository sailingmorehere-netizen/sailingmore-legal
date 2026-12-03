"""Tâche 84 : le gabarit de la story perd sa feuille écrite à la main et passe par la passe D5."""
import re
from pathlib import Path

f = Path(__file__).resolve().parent / "site_story_du_jour.py"
t = f.read_text(encoding="utf-8")
debut = t.index("def page_du_jour(")
fin = t.index("def _copier_tailles(")
bloc = re.sub(r"<style>\n.*?</style>\n", "", t[debut:fin], count=1, flags=re.S)
t = t[:debut] + bloc + t[fin:]
ancien = '    page.write_text(page_du_jour(jour, feuilles, eventail), encoding="utf-8")\n'
nouveau = ('    import peau_d5_divers  # noqa: PLC0415  (la peau D5 de la famille `divers`)\n'
           '    page.write_text(peau_d5_divers.habiller(page_du_jour(jour, feuilles, eventail), f"stories/{jour}.html"),\n'
           '                    encoding="utf-8")\n')
if ancien in t:
    t = t.replace(ancien, nouveau, 1)
f.write_text(t, encoding="utf-8")
compile(t, str(f), "exec")

# Essai à blanc du gabarit, sans écrire de page.
import peau_d5_divers as D  # noqa: E402
import site_story_du_jour as S  # noqa: E402

h = D.habiller(S.page_du_jour("2026-11-29", [{"nom": "01.png"}], None), "stories/2026-11-29.html")
print("repère", 'data-peau="d5"' in h, "| anciennes", [c for c in ("e23a3e", "0f2a3c", "0f2438", "0b1d2a") if c in h],
      "| barre", h.count('class="entete"'), "| pied", h.count('class="pied"'))
for n in ("accueil_site.py", "peau_d5_divers.py"):
    p = f.parent / n
    compile(p.read_text(encoding="utf-8"), str(p), "exec")
print("compilation : ok")

import accueil_2026, tete_page  # noqa: E402,E401
print("marques identiques", accueil_2026.MARQUE_D5 == tete_page.peau().MARQUE_D5)
# La passe rejouée ne doit plus rien changer.
print(D.passer(tete_page.SITE))

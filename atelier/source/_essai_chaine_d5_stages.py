#!/usr/bin/env python3
"""Rejoue la chaîne des pages stages (générateurs, passes d'habillage, D5, découpage) dans un dossier
d'essai de la copie : la reconstruction garde-t-elle la peau ? Ne touche pas au site."""
import os
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
os.environ["SITE_ROOT"] = os.environ["SAILINGMORE_RACINE"] = str(R)
sys.path.insert(0, str(R / "scripts"))
T = R / "cache" / "essai-d5-stages"
T.mkdir(parents=True, exist_ok=True)

import accueil_site as A  # noqa: E402
import comparatif_stages_page  # noqa: E402
import comparatif_teambuilding_page  # noqa: E402
import decoupe_index  # noqa: E402
import peau_d5_stages  # noqa: E402
import references_page  # noqa: E402
import stages_page  # noqa: E402
import teambuilding_page  # noqa: E402
import verifie_peau_d5  # noqa: E402

assert str(A.SITE).startswith(str(R)), A.SITE
stages_page.ecrire_page(T)
stages_page.ecrire_ecoles(T)
comparatif_stages_page.ecrire_page(T)
teambuilding_page.ecrire_page(T)
comparatif_teambuilding_page.ecrire_page(T)
try:
    (T / "references.html").write_text(references_page.page(), encoding="utf-8")
except KeyError as e:
    print("références non écrites :", e)
A.SITE = T
for nom in ("poser_mer_partout", "poser_entete_partout", "poser_langue_partout"):
    print(nom, getattr(A, nom)())
print(peau_d5_stages.passer(T))
print(decoupe_index.passer(T)["trop_lourdes"])
fs = peau_d5_stages.pages(T)
ko = [f.name for f in fs if not verifie_peau_d5.en_d5(str(f))]
s = (T / "stages.html").read_text(encoding="utf-8")
i = s.find("<main")
print(len(fs), "pages, hors D5 :", ko[:5])
print("barre :", s.count('<header class="entete">'), "| questionnaire en tête :", 'id="qs"' in s[i:i + 300],
      "| ancienne mer :", "mer-louvoyage" in s)

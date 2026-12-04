"""Tâche 82 : contrôle du support « Aile et planche » sur les pages construites + familles Python."""
import collections
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ICI / "scripts"))
import os
os.environ["SAILINGMORE_RACINE"] = os.environ["SITE_ROOT"] = str(ICI)
import decoupe_index
import stages_page as S

site = ICI / "projets/sailingmore/site"
ko = []
for rel in ["stages.html"] + [f"{l}/stages.html" for l in ("de", "en", "es", "it", "pt")]:
    h = decoupe_index.entier(site / rel)
    for attendu in ('"fam_aile": "Aile et planche"', '"fam_aile": "Wing and board"', "var SUPPORT_ANCIEN=",
                    "'fam_croisiere','fam_deriveur','fam_aile','fam_pumpfoil'", 'id="ecoles-aile"',
                    'id="ecoles-kite"', 'id="ecoles-wingfoil"', 'id="ecoles-planche"', 'data-c="fam_aile"'):
        if attendu not in h:
            ko.append(f"{rel} : manque {attendu}")
    for interdit in ('"fam_kite":', '"fam_wingfoil":', '"fam_planche":', 'data-c="fam_kite"'):
        if interdit in h:
            ko.append(f"{rel} : reste {interdit}")
    print(rel, "lu")

d = S.charger()
offres = [o for o in d["offres"] if S.affichable(o) and not S.non_stage(o.get("titre"), o.get("prix_eur"))]
fines = collections.Counter(S._famille_fine(o) for o in offres)
groupe = collections.Counter(S._famille(o) for o in offres)
print("avant :", {k: fines[k] for k in S.SUPPORTS_AILE})
print("après : fam_aile =", groupe["fam_aile"], "sur", len(offres))
assert groupe["fam_aile"] == sum(fines[k] for k in S.SUPPORTS_AILE)

rx = re.compile(r"^(fam_)?(aile|wing|wingfoil|kite|planche)$")   # jumeau de SUPPORT_ANCIEN
for v in ("aile", "wing", "kite", "planche", "wingfoil", "fam_kite", "fam_wingfoil", "fam_planche"):
    assert rx.match(v), v
for v in ("fam_pumpfoil", "fam_deriveur", ""):
    assert not rx.match(v), v
print("\n".join(ko) or "OK")
sys.exit(1 if ko else 0)

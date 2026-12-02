"""Tâche 6 (02/12/2026) : retire la fausse date de l'offre Seafarer « Sailing & Windsurfing Academy ».
La page `lien` dit « 2027 dates on request » ; le « 5 to 19 December 2026 » relevé venait du bandeau
promotionnel d'une location de bateau en Martinique. Rejouable."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent
P = R / "projets/sailingmore/stages.json"
LIEN = "https://seafarersailing.co.uk/rya-training-centres/instructor-courses/"

brut = P.read_text(encoding="utf-8")
d = json.loads(brut)
cible = [o for o in d["offres"] if o["lien"] == LIEN and o.get("debut") == "2026-12-05"]
if cible:
    sauve = P.with_name("stages.json.bak-avant-reprise6")
    if not sauve.exists():
        shutil.copy2(P, sauve)
    for o in cible:
        o.update(debut=None, fin=None, duree_jours=None, debut_ecarte="bandeau promotionnel d'une autre offre")
        o.pop("debut_src", None)
        o.pop("duree_src", None)
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1 if brut.startswith("{\n") else None), encoding="utf-8")
print("dates retirées :", len(cible))

# Reconstruction d'essai dans un dossier neuf de la copie.
sys.path.insert(0, str(R / "scripts"))
import stages_page  # noqa: E402

essai = Path(tempfile.mkdtemp(prefix="_t6_essai_", dir=R))
print("offres publiables :", stages_page.ecrire_page(essai))
h = (essai / "stages.html").read_text(encoding="utf-8")
print("« du 05/12/26 au 19/12/26 » encore présent :", "du 05/12/26 au 19/12/26" in h)

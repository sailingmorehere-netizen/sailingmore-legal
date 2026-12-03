#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 56 : les 3 offres au lien mort (idempotent). Pages lues le 03/12/2026.
Réversible : projets/sailingmore/stages.json.bak-avant-56."""
import json
from pathlib import Path

F = Path(__file__).resolve().parents[1] / "projets/sailingmore/stages.json"
JOUR = "2026-12-03"
LAGOO = "https://lagoo.ch/products/segelschein-paket-grundkurs-intensivkurs"
OLTRE = "https://www.oltremare.it/corso-spinnaker/"
PRO = "https://proyacht.sk/kapitanske-kurzy/vodca-maleho-plavidla/"

brut = F.read_text(encoding="utf-8")
d = json.loads(brut)
vus = {o["lien"]: o for o in d["offres"] if o.get("lien") in (LAGOO, OLTRE, PRO)}
if not vus:
    raise SystemExit("déjà appliqué : aucun des 3 anciens liens")
assert len(vus) == 3, sorted(vus)
bak = F.with_name("stages.json.bak-avant-56")
if not bak.exists():
    bak.write_text(brut, encoding="utf-8")

o = vus[LAGOO]
o["hors_offre"] = True
o["hors_offre_motif"] = ("cours retiré : page en 404 et aucun forfait Grundkurs + Intensivkurs au catalogue "
                         "lagoo.ch (lu le 03/12/2026, tâche 56)")

# Calendrier de l'école : « Spinnaker, 3-4 luglio 2027, 2 giornate, su richiesta ».
o = vus[OLTRE]
o.update(lien="https://www.oltremare.it/corsi-di-vela-in-adriatico/", debut="2027-07-03", fin="2027-07-04",
         duree_jours=2, prix=None, prix_eur=None, prix_publie=False, verifie=JOUR)

# Les adresses réécrites de proyacht.sk répondent 404 ; la même page répond par ?pagename= (590 € A+B+C).
vus[PRO].update(lien="https://proyacht.sk/?pagename=kapitanske-kurzy/vodca-maleho-plavidla", verifie=JOUR)

F.write_text(json.dumps(d, ensure_ascii=False, indent=2) + ("\n" if brut.endswith("\n") else ""),
             encoding="utf-8")
print("3 offres réglées")

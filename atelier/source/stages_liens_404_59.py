#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 59 (03/12/2026) : les trois offres au lien 404. Idempotent.

Pro-yacht : seules les adresses « propres » du site répondent 404, la page du cours répond par
`?pagename=` (même prix, 590 €). Lagoo et Oltremare : plus de page, offres retirées avec motif."""
import json
from pathlib import Path

F = Path(__file__).resolve().parents[1] / "projets/sailingmore/stages.json"
REPARE = {
    "https://proyacht.sk/kapitanske-kurzy/vodca-maleho-plavidla/":
        "https://proyacht.sk/?pagename=kapitanske-kurzy/vodca-maleho-plavidla",
}
RETIRE = {
    "https://lagoo.ch/products/segelschein-paket-grundkurs-intensivkurs":
        "lien en 404, forfait absent du catalogue de l’école (tâche 59, 03/12/2026)",
    "https://www.oltremare.it/corso-spinnaker/":
        "lien en 404, aucune nouvelle page du cours ; dates publiées de 2026 passées (tâche 59, 03/12/2026)",
}


def main():
    brut = F.read_text(encoding="utf-8")
    d = json.loads(brut)
    n = 0
    for o in d["offres"]:
        lien = o.get("lien")
        if lien in REPARE:
            o["lien"] = REPARE[lien]
            o["verifie"] = "2026-12-03"
            n += 1
        elif lien in RETIRE and not o.get("hors_offre"):
            o["hors_offre"] = True
            o["hors_offre_motif"] = RETIRE[lien]
            n += 1
    if n:
        sortie = json.dumps(d, ensure_ascii=False, indent=1)
        F.write_text(sortie + ("\n" if brut.endswith("\n") else ""), encoding="utf-8")
    print(f"{n} offre(s) modifiée(s)")


if __name__ == "__main__":
    main()

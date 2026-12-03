#!/usr/bin/env python3
"""Tâche 17 : prix BH Marine lus le 03/12/2026 sur la page de cours de l'école (texte servi).

Les pages `lien` (booking-calendar) n'affichent le montant qu'après exécution du JavaScript.
Prix retenu : le plus bas affiché (couchette en cabine partagée). Rejouable.
"""
import json
from pathlib import Path

F = Path(__file__).resolve().parent.parent / "projets/sailingmore/stages.json"
BASE = "https://www.bhmarine.co.uk/training/courses/sail-cruising/"
# fin du lien de l'offre : (page de cours, prix en livres)
PRIX = {
    "rya-competent-crew-practical-course": ("competent-crew", 799),
    "rya-day-skipper-practical-sail": ("day-skipper", 799),
    "start-yachting-course-1": ("start-yachting", 430),
    "rya-yachtmaster-coastal-preparation-sail": ("yachtmaster-coastal-preparation", 799),
    "rya-yachtmaster-offshore-preparation-sail": ("yachtmaster-offshore-preparation", 799),
    "rya-yachtmaster-fast-track-programme-sail": ("-yacht-master-fast-track-program", 13500),
}


def main():
    brut = F.read_text(encoding="utf-8")
    d = json.loads(brut)
    n = 0
    for o in d["offres"]:
        cle = o.get("lien", "").rstrip("/").rsplit("/", 1)[-1]
        if o.get("ecole_slug") != "bhmarine" or cle not in PRIX or o.get("prix_eur"):
            continue
        page, prix = PRIX[cle]
        o.update(prix=prix, devise="GBP", prix_eur=round(prix * d["taux"]["GBP"]),
                 prix_publie=True, prix_src=BASE + page)
        n += 1
    indent = 1 if brut.startswith('{\n ') and not brut.startswith('{\n  ') else 2 if brut.startswith('{\n  ') else None
    sortie = json.dumps(d, ensure_ascii=False, indent=indent)
    F.write_text(sortie + ("\n" if brut.endswith("\n") else ""), encoding="utf-8")
    print(f"{n} prix posés")


if __name__ == "__main__":
    main()

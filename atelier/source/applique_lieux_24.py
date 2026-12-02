#!/usr/bin/env python3
"""Tâche 24 : pose `lieu` (lieu_src = "page") quand la page `lien` l'écrit ; sinon laisse vide.

Pages relues le 02/12/2026. Idempotent. Réversible : retirer `lieu` et `lieu_src` des liens ci-dessous.
"""
import json
import shutil
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "projets/sailingmore/stages.json"
LIEUX = {
    "https://www.debird.nl/zeilschool/zeilschoolvloot/": "Heeg",
    "https://www.neilson.co.uk/beach/activities/dinghy-sailing-holidays":
        "Paleros, Analipsi, Rhodes, Paklenica, Budoni",
    "https://www.neilson.co.uk/sailing": "Vounaki, Paleros",
    "https://seafarersailing.co.uk/advice/skippered-flotilla-sailing/":
        "Kiato, Korfos, Kos, Sporades, Céphalonie, Lefkas, Split, Pula, Venise, Palerme, Fethiye, Phuket, Tortola",
    "https://tiptopsailing.nl/zeilvakanties/": "Grèce, Croatie, Turquie, Pays-Bas, France, Italie",
    "https://tiptopsailing.nl/zeilvakanties/flottielje-zeilen/": "Lefkas, Corfou, Croatie, Turquie",
    "https://tiptopsailing.nl/zeilvakanties/meezeilen/": "Corfou, Grèce, Croatie",
    "https://ventdularge.org/formation-voilier/sejours-educatifs-jeunes-en-difficultes/":
        "La Rochelle, Irlande, Bretagne, Canaries, Cap-Vert, Antilles, Corse",
    "https://seafarersailing.co.uk/rya-training-centres/yachtmaster-scheme/day-skipper-shorebased/": "En ligne",
    "https://seafarersailing.co.uk/rya-training-centres/yachtmaster-scheme/coastal-skipper-shorebased/": "En ligne",
}


def main() -> None:
    brut = P.read_text(encoding="utf-8")
    base = json.loads(brut)
    n = 0
    for o in base["offres"]:
        lieu = LIEUX.get(o.get("lien"))
        if lieu and not o.get("lieu"):
            o["lieu"], o["lieu_src"] = lieu, "page"
            n += 1
    if n:
        sauve = P.with_name(P.name + ".bak-avant-24")
        if not sauve.exists():
            shutil.copy2(P, sauve)
        texte = json.dumps(base, ensure_ascii=False, indent=1)
        P.write_text(texte + ("\n" if brut.endswith("\n") else ""), encoding="utf-8")
    reste = [o for o in base["offres"] if not o.get("lieu")]
    print("posés", n, "| vides", len(reste), "| dont hors_offre", sum(bool(o.get("hors_offre")) for o in reste),
          "| dont ni hors_offre ni info", sum(not (o.get("hors_offre") or o.get("info")) for o in reste))
    for o in reste:
        print(" ", "H" if o.get("hors_offre") else "-", "I" if o.get("info") else "-", o["ecole"], "|", o["titre"], "|", o["lien"])


if __name__ == "__main__":
    main()

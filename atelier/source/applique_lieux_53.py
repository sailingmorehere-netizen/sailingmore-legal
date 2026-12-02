#!/usr/bin/env python3
"""Tâche 53 (02/12/2026) : pose `lieu` sur les offres de stages.json qui n'en ont pas.

lieu_src = "page" : lieu écrit sur la page `lien` (relue le 02/12/2026).
lieu_src = "ecole-pays" : aucun lieu lisible ; pays déjà porté par la fiche, précision pays.
Idempotent. Réversible : retirer `lieu` et `lieu_src` là où `lieu_src` est posé par ce script.
"""
import json
import shutil
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "projets/sailingmore/stages.json"
BVI = "Îles Vierges britanniques, Croatie"
PAGE = {
    "/sailing/advanced": "Croatie",  # offre à 4 480 $ : la semaine de Croatie
    "/asa-105-sailing-course": "Saint-Martin, Croatie",
    "/asa-106-sailing-course": "Saint-Martin, Croatie",
    "/asa-101-sailing-course": BVI + ", Polynésie française, Grèce, Madère, Thaïlande",
    "/asa-103-sailing-course": BVI + ", Polynésie française, Grèce, Madère, Thaïlande",
    "/asa-104-sailing-course": BVI + ", Polynésie française, Grèce, Madère, Thaïlande",  # Tahiti inclus
    "/asa-114-sailing-course": BVI + ", Polynésie française, Grèce, Thaïlande",
    "/day-skipper-shorebased/": "En ligne",
    "/coastal-skipper-shorebased/": "En ligne",
}


def main() -> None:
    brut = P.read_text(encoding="utf-8")
    base = json.loads(brut)
    n = {"page": 0, "ecole-pays": 0}
    for o in base["offres"]:
        if o.get("lieu"):
            continue
        lieu = next((v for k, v in PAGE.items() if o.get("lien", "").endswith(k)), None)
        src = "page" if lieu else "ecole-pays"
        if not lieu:
            lieu = o.get("pays_nom") or o.get("ecole_pays_nom")
            o["precision"] = "pays"
        if lieu:
            o["lieu"], o["lieu_src"] = lieu, src
            n[src] += 1
    sauve = P.with_name(P.name + ".bak-avant-53")
    if sum(n.values()):
        if not sauve.exists():
            shutil.copy2(P, sauve)
        texte = json.dumps(base, ensure_ascii=False, indent=1)
        P.write_text(texte + ("\n" if brut.endswith("\n") else ""), encoding="utf-8")
    print(n)


if __name__ == "__main__":
    main()

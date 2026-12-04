"""Tâche 16 : prix lu le 04/12/2026 sur la page `lien` de l'offre. Rejouable."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent.parent / "projets/sailingmore/stages.json"
# lien : (prix, devise) — « VMP kategória A + B + C aj plachetnice … 590 € »
PRIX = {"https://proyacht.sk/?pagename=kapitanske-kurzy/vodca-maleho-plavidla": (590, "EUR")}


def main():
    brut = F.read_text(encoding="utf-8")
    d = json.loads(brut)
    n = 0
    for o in d["offres"]:
        if o.get("lien") not in PRIX or o.get("prix_eur") or "A+B+C" not in o.get("titre", ""):
            continue
        prix, devise = PRIX[o["lien"]]
        o.update(prix=prix, devise=devise, prix_eur=round(prix * d["taux"][devise]), prix_publie=True)
        n += 1
    indent = 1 if brut.startswith('{\n ') and not brut.startswith('{\n  ') else 2 if brut.startswith('{\n  ') else None
    F.write_text(json.dumps(d, ensure_ascii=False, indent=indent) + ("\n" if brut.endswith("\n") else ""), encoding="utf-8")
    print(f"{n} prix posés")


if __name__ == "__main__":
    main()

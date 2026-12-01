#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Critères des tâches laissées par l'inspection n°38 (01/12/2026). Sort 0 quand la tâche est faite.

sessions : aucune offre affichable dont la session écrite est finie avant le 01/12/2026, ni dont
           duree_jours dépasse la plage debut-fin.
guide    : la page « Which Sailing Course Is Right for You? » (Happy Sailing) n'est plus une offre, et les
           planchers de non-régression tiennent.
barriere : stages_page.py appelle le contrôle de conversion avant de construire, et la base le passe.
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
OFFRES = json.loads((SCRIPTS.parent / "projets/sailingmore/stages.json").read_text(encoding="utf-8"))["offres"]
ACTIVES = [o for o in OFFRES if not o.get("hors_offre")]


def lance(nom):
    return subprocess.run([sys.executable, str(SCRIPTS / nom)]).returncode


def main():
    quoi = sys.argv[1] if len(sys.argv) > 1 else ""
    if quoi == "sessions":
        mauvaises = []
        for o in ACTIVES:
            debut, fin = o.get("debut"), o.get("fin")
            if debut and (fin or debut) < "2026-12-01":
                mauvaises.append((o, "session finie"))
            elif debut and fin and o.get("duree_jours"):
                if o["duree_jours"] > (date.fromisoformat(fin) - date.fromisoformat(debut)).days + 1:
                    mauvaises.append((o, "durée plus longue que la plage"))
        for o, pourquoi in mauvaises:
            print(f"{pourquoi} : {o['ecole']} | {o['titre']} | {o.get('debut')} {o.get('fin')} | {o['lien']}")
        print(f"{len(mauvaises)} offre(s) à reprendre")
        return 1 if mauvaises else 0
    if quoi == "guide":
        reste = [o for o in ACTIVES if "happysailing.ca/which-course" in o.get("lien", "")]
        print(f"page guide encore affichée : {len(reste)}")
        return 1 if reste else lance("verifie_stages_non_regression.py")
    if quoi == "barriere":
        if "convertit_prix_stages" not in (SCRIPTS / "stages_page.py").read_text(encoding="utf-8"):
            print("stages_page.py n'appelle pas convertit_prix_stages.py")
            return 1
        return lance("convertit_prix_stages.py")
    print(__doc__)
    return 2


sys.exit(main())

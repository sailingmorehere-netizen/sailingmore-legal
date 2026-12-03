#!/usr/bin/env python3
"""Tâche 20 (reprise, 03/12/2026) : pose `lieu` d'après la copie locale de la page `lien` (cache/debut53, 25/11/2026).

Chaque lieu n'est écrit que si la phrase témoin est encore dans la copie. Idempotent.
Réversible : retirer `lieu`, `lieu_src`, `lieu_releve` là où `lieu_releve` = "2026-11-25".
"""
import hashlib
import html
import json
import re
import shutil
from pathlib import Path

R = Path(__file__).resolve().parent.parent
P = R / "projets/sailingmore/stages.json"
S = "https://sailingvirgins.com/"
A = S + "asa-certifications/asa-"
AVANCE = ("Saint-Martin, Croatie", ["February in St Martin and July in Croatia"])
AVANCE2 = ("Saint-Martin, Croatie", ["St Martin in February and Croatia in July"])
IVB, SM, PF = "Îles Vierges britanniques", "Saint-Martin", "Polynésie française"
OU = "Where You Can Take ASA %s British Virgin Islands Croatia French Polynesia Greece "
CINQ = IVB + ", Croatie, Polynésie française, Grèce, Madère, Thaïlande"
LIEUX = {
    S + "sailing/advanced": AVANCE2,
    A + "105-sailing-course": AVANCE,
    A + "106-sailing-course": AVANCE,
    A + "101-sailing-course": (CINQ, [OU % 101 + "Madeira Thailand"]),
    A + "103-sailing-course": (CINQ, [OU % 103 + "Madeira Thailand"]),
    A + "104-sailing-course": (CINQ + ", Tahiti", [OU % 104 + "Madeira Thailand Tahiti"]),
    A + "114-sailing-course": (IVB + ", Croatie, Polynésie française, Grèce, Thaïlande", [OU % 114 + "Thailand"]),
    S + "sailing/girls-only": (IVB + ", Croatie, Grèce", ["Our Girls Only courses run in: - **BVI"]),
    S + "sailing/performance": (IVB + ", Grèce, Croatie", ["We run performance courses in destinations"]),
    # pages rubrique : destinations des départs listés sur la page
    S + "sailing/intro-to-sailing": (f"{IVB}, {SM}, Patagonie, {PF}", ["Upcoming Intro Experiences", "French Polynesia Catamaran Adventure"]),
    S + "sailing/beginner": (f"{IVB}, {SM}, Patagonie, {PF}", ["Upcoming Beginner Courses", "French Polynesia Catamaran Adventure"]),
    S + "sailing/monohull": (f"{IVB}, {SM}, Patagonie, Croatie, {PF}", ["Upcoming Monohull Courses", "Croatia Sailing Adventure"]),
    S + "sailing/catamaran": (f"{IVB}, {SM}, {PF}, Thaïlande", ["Upcoming catamaran weeks", "catamaran course weeks sail the British Virgin Islands"]),
    S + "sailing/exvirgins-week": (f"{IVB}, {SM}, Patagonie", ["Upcoming exVirgins Weeks", "Patagonia Adventure Sailing Course"]),
    S + "sailing/luxury": (PF, ["Upcoming Luxury Courses", "Luxury Catamaran French Polynesia"]),
}


def texte(lien):
    f = R / "cache/debut53" / (hashlib.md5(lien.encode()).hexdigest() + ".html")
    t = f.read_text(encoding="utf-8", errors="ignore")
    t = re.sub(r"(?is)<(script|style|svg|noscript)\b.*?</\1>|<!--.*?-->", " ", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def main():
    brut = P.read_text(encoding="utf-8")
    base = json.loads(brut)
    n = 0
    for o in base["offres"]:
        if o.get("lieu") or o.get("lien") not in LIEUX:
            continue
        lieu, temoins = LIEUX[o["lien"]]
        t = texte(o["lien"])
        absents = [x for x in temoins if x not in t]
        if absents:
            print("non écrit :", o["lien"], absents)
            continue
        o.update(lieu=lieu, lieu_src="page", lieu_releve="2026-11-25")
        n += 1
    if n:
        sauve = R / "cache/stages.avant-lieux20.json"
        if not sauve.exists():
            shutil.copy2(P, sauve)
        sortie = json.dumps(base, ensure_ascii=False, indent=1)
        P.write_text(sortie + ("\n" if brut.endswith("\n") else ""), encoding="utf-8")
    reste = [o for o in base["offres"] if not o.get("lieu")]
    print("posés", n, "| vides", len(reste))
    for o in reste:
        print(" ", "hors_offre" if o.get("hors_offre") else "affichée", "|", o["ecole"], "|", o["titre"], "|", o["lien"])


if __name__ == "__main__":
    main()

# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Régates manage2sail sans lien à plusieurs organisateurs : relit leur ligne dans la recherche
manage2sail (lecture seule) et note les clubs LIÉS dans sa colonne « club ».

    python3 scripts/regates_liens_coorganisateurs.py          # relève dans _t30_lignes.json
"""
import html as H
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from regates_liens_club_repli import B, RECHERCHE, lit

SORTIE = B.parent.parent / "_t30_lignes.json"


def txt(s):
    return " ".join(H.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def main():
    d = json.loads((B / "regates.json").read_text(encoding="utf-8"))
    vides = [e for e in d["regates"] if not e.get("lien")]
    cles = {(txt(e["nom"]), e["debut"]) for e in vides}
    trouve, exemples = [], []
    for a in sorted({e["debut"][:4] for e in vides}):
        h = lit(RECHERCHE.format(a, 1))
        m = re.search(r'filterYear=\d+&amp;page=(\d+)">Last', h)
        n = int(m.group(1)) if m else 1
        with ThreadPoolExecutor(6) as ex:
            pages = [h] + list(ex.map(lambda p: lit(RECHERCHE.format(a, p)), range(2, n + 1)))
        print(a, n, "pages, vides :", sum(not p for p in pages), flush=True)
        for p in pages:
            for tr in re.findall(r"(?s)<tr[^>]*>(.*?)</tr>", p):
                tds = re.findall(r"(?s)<td[^>]*>(.*?)</td>", tr)
                if len(tds) < 7:
                    continue
                dd = txt(tds[1])
                if not re.match(r"\d{2}\.\d{2}\.", dd):
                    continue
                cle = (txt(tds[3]), f"{a}-{dd[3:5]}-{dd[:2]}")
                if cle in cles:
                    trouve.append({"nom": cle[0], "debut": cle[1], "tds": tds})
    SORTIE.write_text(json.dumps(trouve, ensure_ascii=False, indent=1), encoding="utf-8")
    print("vides", len(vides), "lignes retrouvées", len(trouve))
    for x in trouve[:3]:
        print(json.dumps(x, ensure_ascii=False)[:2500])


if __name__ == "__main__":
    main()

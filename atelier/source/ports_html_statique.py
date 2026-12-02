# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""ports.html : le contenu en HTML réel, pas seulement dans le tableau JavaScript (tâche 76, 02/12/2026).

`poser(html)` lit `D=[...]` (la base des ports embarquée dans la page) et écrit avant `</body>` :
un tableau des pays (nombre de ports relevés, lien vers l'index des fiches), les fiches de ports
les plus renseignées par pays (liens en dur) et la ligne de liens vers les pages du site.
Idempotent (repères). Une seule source : les données de la page. Retirer l'appel dans
`_generer_ports.py` pour revenir en arrière."""
from __future__ import annotations

import html as H
import json
import re
import sys
import os

DEBUT, FIN = "<!--ports-statique-debut-->", "<!--ports-statique-fin-->"
PAR_PAYS = 12  # fiches listées par pays


def _donnees(page: str) -> list:
    i = page.find(", D=")
    if i < 0:
        return []
    try:
        d, _ = json.JSONDecoder().raw_decode(page[i + 4:])
    except ValueError:
        return []
    return d


def poser(page: str) -> str:
    D = _donnees(page)
    if not D:
        return page
    pays: dict[str, dict] = {}
    for d in D:
        code = d[2] or "?"
        p = pays.setdefault(code, {"nom": (d[14] if len(d) > 14 and d[14] else d[12] if len(d) > 12 and d[12] else code),
                                   "n": 0, "fiches": []})
        p["n"] += 1
        if len(d) > 13 and d[13]:
            p["fiches"].append((d[6] or 0, d[1], d[13], d[5]))
    lignes = "".join(f'<tr><th scope="row">{H.escape(str(p["nom"]))}</th><td>{p["n"]}</td>'
                     f'<td>{len(p["fiches"])}</td></tr>'
                     for _, p in sorted(pays.items(), key=lambda kv: str(kv[1]["nom"]).lower()))
    fiches = ""
    for _, p in sorted(pays.items(), key=lambda kv: str(kv[1]["nom"]).lower()):
        if not p["fiches"]:
            continue
        top = sorted(p["fiches"], key=lambda f: (-f[0], f[1].lower()))[:PAR_PAYS]
        fiches += (f'<h3>{H.escape(str(p["nom"]))}</h3><ul>'
                   + "".join(f'<li><a href="{H.escape(f[2])}">{H.escape(f[1])}</a></li>' for f in sorted(top, key=lambda f: f[1].lower()))
                   + "</ul>")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import site_blocks
    bloc = (f'{DEBUT}<section id="ports-statique" style="max-width:60rem;margin:0 auto;padding:0 1.2rem 3rem;color:#eef3f7">'
            "<h2>Les ports par pays</h2>"
            f"<p>La base compte {len(D)} ports, marinas et mouillages nommés dans {len(pays)} pays. "
            "Le tableau donne, pour chaque pays, le nombre de ports relevés et le nombre de fiches détaillées "
            "disponibles ; la liste dessous cite les ports les plus renseignés de chaque pays. "
            "Toutes les fiches sont réunies dans <a href=\"/ports/index.html\">l'index des fiches de ports</a>.</p>"
            "<table style=\"border-collapse:collapse;font-size:.85rem\"><caption style=\"text-align:left;padding-bottom:.4rem\">"
            "Ports relevés (OpenStreetMap, EMODnet) et fiches par pays</caption>"
            "<thead><tr><th scope=\"col\">Pays</th><th scope=\"col\">Ports relevés</th><th scope=\"col\">Fiches</th></tr></thead>"
            f"<tbody>{lignes}</tbody></table>"
            f"<h2>Fiches de ports</h2>{fiches}"
            f"<h2>Le reste du site</h2>{site_blocks.liens_pages('ports.html')}"
            f"<style>#ports-statique th,#ports-statique td{{border:1px solid rgba(255,255,255,.18);padding:.25rem .5rem;text-align:left}}"
            f"#ports-statique a{{color:#8fd0f5}}#ports-statique h3{{font-size:.95rem;margin:1rem 0 .3rem}}"
            f"#ports-statique ul{{columns:3 12rem;padding-left:1rem;margin:.2rem 0}}</style>"
            f"</section>{FIN}")
    page = re.sub(re.escape(DEBUT) + r".*?" + re.escape(FIN), "", page, flags=re.S)
    i = page.rfind("</body>")
    return page[:i] + bloc + page[i:] if i >= 0 else page + bloc


if __name__ == "__main__":
    t = open(sys.argv[1], encoding="utf-8").read()
    open(sys.argv[2] if len(sys.argv) > 2 else sys.argv[1], "w", encoding="utf-8").write(poser(t))

#!/usr/bin/env python3
"""Génère site/comparatif-bateaux.html depuis scripts/bateaux_cotes.json + bateaux.json.

Une ligne par bateau : cotes (loa, mât, tirant) et prix moyen constaté (source + date)
ou la raison pour laquelle il n'est pas publié. Une seule source : bateaux_cotes.json.
"""
from __future__ import annotations
import json
from html import escape as e
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SITE = RACINE / "projets" / "sailingmore" / "site"
cotes = json.loads((RACINE / "scripts" / "bateaux_cotes.json").read_text(encoding="utf-8"))["bateaux"]
noms = json.loads((SITE / "bateaux.json").read_text(encoding="utf-8"))["bateaux"]


def m(v):
    return "—" if v is None else f"{v:g} m".replace(".", ",")


lignes = []
for slug in sorted(cotes, key=lambda s: noms.get(s, s).casefold()):
    b = cotes[slug]
    if b.get("prix_moyen_eur") is None:
        prix = f'<span class="d">non publié — {e(b.get("prix_note", ""))}</span>'
    else:
        prix = (f'{b["prix_moyen_eur"]:,} €'.replace(",", " ") +
                f' <span class="d">({e(b["prix_source"])}, relevé du {e(b["prix_date"])})</span>')
    lignes.append(f'<tr><th scope="row">{e(noms.get(slug, slug))}</th><td>{m(b.get("loa_m"))}</td>'
                  f'<td>{m(b.get("mat_m"))}</td><td>{m(b.get("tirant_m"))}</td><td>{prix}</td></tr>')

html = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Comparatif des bateaux du cours : cotes et prix | Sailing More</title>
<meta name="description" content="Comparatif des neuf bateaux du cours de voile : longueur, hauteur de mât, tirant d'eau et prix moyen constaté quand il est public.">
<link rel="canonical" href="https://sailingmore.fr/comparatif-bateaux.html">
</head><body><main>
<p><a href="bateaux/">← Fiches bateaux</a></p>
<h1>Comparatif des bateaux du cours</h1>
<p>Cotes relevées sur les sources citées dans chaque fiche. Un prix n'est affiché que s'il a une source et une date ; sinon la case dit pourquoi il manque.</p>
<table>
<thead><tr><th scope="col">Bateau</th><th scope="col">Longueur</th><th scope="col">Mât</th><th scope="col">Tirant</th><th scope="col">Prix moyen constaté</th></tr></thead>
<tbody>
{chr(10).join(lignes)}
</tbody></table>
</main></body></html>
"""
(SITE / "comparatif-bateaux.html").write_text(html, encoding="utf-8")
print(f"{len(lignes)} lignes écrites")

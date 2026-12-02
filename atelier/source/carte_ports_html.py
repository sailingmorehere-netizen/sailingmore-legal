# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Carte du Léman : les ports en HTML réel, pas seulement dans le JSON (tâche 76, 02/12/2026).

`poser(html)` lit le bloc JSON `<script id="d">` de la page (douze ports, équipements et balises
relevés sur OpenStreetMap) et écrit, avant `</body>` :
  - un texte de présentation et un tableau des ports (nom, latitude, longitude) ;
  - un tableau des distances entre ports, à vol d'oiseau, en milles nautiques et en kilomètres ;
  - la liste des havres et équipements nommés dans OpenStreetMap ;
et pose dans le JSON-LD de la page un `ItemList` de `Place` (propriété `mainEntity` de la WebPage).
Idempotent : le bloc est entouré de repères et remplacé à chaque appel. Une seule source : les
données de la carte. Rien d'inventé : distances calculées (haversine), pas de profondeur annoncée.
Retirer l'appel dans `accueil_site.sortir_le_site` pour revenir en arrière."""
from __future__ import annotations

import html as H
import json
import math
import re

DEBUT, FIN = "<!--ports-html-debut-->", "<!--ports-html-fin-->"
NM = 1.852  # km par mille nautique
TYPES = {"harbour": "havre", "marina": "port de plaisance", "slipway": "cale de mise à l'eau",
         "boat_hoist": "grue à bateaux", "fuel": "carburant", "ferry_terminal": "embarcadère",
         "pier": "ponton", "lighthouse": "phare"}


def _km(a: tuple[float, float], b: tuple[float, float]) -> float:
    (lo1, la1), (lo2, la2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = p2 - p1, math.radians(lo2 - lo1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(h))


def _fr(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def _bloc(d: dict) -> str:
    ports = [(p[0], p[1], p[2]) for p in d.get("ports", [])]
    if not ports:
        return ""
    ports.sort(key=lambda p: p[1])  # d'ouest en est, comme le lac
    lignes = "".join(f"<tr><th scope=\"row\">{H.escape(n)}</th><td>{la:.4f}</td><td>{lo:.4f}</td></tr>"
                     for n, lo, la in ports)
    entete = "".join(f'<th scope="col">{H.escape(n)}</th>' for n, _, _ in ports)
    matrice = ""
    for n, lo, la in ports:
        cel = ""
        for n2, lo2, la2 in ports:
            if n == n2:
                cel += "<td>—</td>"
            else:
                k = _km((lo, la), (lo2, la2))
                cel += f"<td>{_fr(k / NM)} M · {_fr(k)} km</td>"
        matrice += f'<tr><th scope="row">{H.escape(n)}</th>{cel}</tr>'
    nommes = [(p[4], p[3] or p[2], p[0], p[1]) for p in d.get("ports_osm", []) if len(p) > 4 and p[4]]
    nommes.sort(key=lambda x: x[0].lower())
    liste = "".join(
        f"<li><b>{H.escape(nom)}</b> — {H.escape(TYPES.get(t, t) or 'équipement')} "
        f"({la:.4f}, {lo:.4f})</li>" for nom, t, lo, la in nommes)
    types = {}
    for p in d.get("ports_osm", []):
        t = (p[3] or p[2]) if len(p) > 3 else ""
        types[t] = types.get(t, 0) + 1
    detail = ", ".join(f"{n} {H.escape(TYPES.get(t, t) or 'divers')}" for t, n in sorted(types.items(), key=lambda x: -x[1]))
    texte = (
        "<h2>Les ports du Léman sur la carte</h2>"
        f"<p>La carte du Léman de Sailing More sert à préparer une sortie : on y pose les points de sa route, "
        f"on lit les distances et les caps, et on voit les fonds par courbes de niveau jusqu'à "
        f"{d.get('prof_max', 0):.0f} mètres au plus profond du lac. Elle repère {len(ports)} ports de référence, "
        f"{len(d.get('balises', []))} balises et feux et {len(d.get('ports_osm', []))} équipements portuaires "
        f"relevés sur OpenStreetMap ({detail}).</p>"
        "<p>Les tableaux ci-dessous reprennent ces données en clair : les coordonnées sont celles de la carte, "
        "les distances sont calculées à vol d'oiseau entre deux ports (un mille nautique vaut 1,852 km). "
        "Sur l'eau, la route réelle est plus longue dès qu'un cap ou une rive s'intercale ; la carte "
        "calcule la route que vous tracez. Ces informations aident à préparer une sortie, elles ne remplacent "
        "ni la carte marine officielle, ni la météo du jour, ni les avis de navigation.</p>"
        "<h3>Ports de référence (d'ouest en est)</h3>"
        "<table><caption>Les ports de la carte et leurs coordonnées (WGS 84, degrés décimaux)</caption>"
        f"<thead><tr><th scope=\"col\">Port</th><th scope=\"col\">Latitude</th><th scope=\"col\">Longitude</th></tr></thead>"
        f"<tbody>{lignes}</tbody></table>"
        "<h3>Distances entre ports</h3>"
        "<div style=\"overflow-x:auto\"><table><caption>Distance à vol d'oiseau entre deux ports, en milles nautiques (M) et en kilomètres</caption>"
        f"<thead><tr><th scope=\"col\">De \\ vers</th>{entete}</tr></thead><tbody>{matrice}</tbody></table></div>"
        + (f"<h3>Havres et équipements nommés</h3><ul>{liste}</ul>" if liste else "")
    )
    return (f'{DEBUT}<section id="ports-html" class="ports-html" style="max-width:62rem;margin:0 auto;padding:1.2rem 1rem 2rem;'
            f'font:16px/1.55 system-ui,sans-serif;color:#1a2a3a;background:#fff">{texte}'
            "<style>.ports-html table{border-collapse:collapse;margin:.6rem 0 1.2rem;font-size:.85rem}"
            ".ports-html th,.ports-html td{border:1px solid #cfd8e0;padding:.3rem .5rem;text-align:left}"
            ".ports-html caption{text-align:left;font-weight:600;padding-bottom:.3rem}"
            ".ports-html thead th{background:#eef3f7}</style></section>" + FIN)


def _ld(d: dict) -> list[dict]:
    return [{"@type": "ListItem", "position": i, "item": {
        "@type": "Place", "name": n,
        "geo": {"@type": "GeoCoordinates", "latitude": round(la, 5), "longitude": round(lo, 5)},
        "containedInPlace": {"@type": "Place", "name": "Lac Léman"}}}
        for i, (n, lo, la) in enumerate(sorted(((p[0], p[1], p[2]) for p in d.get("ports", [])), key=lambda p: p[1]), 1)]


def poser(html: str) -> str:
    m = re.search(r'<script id="d" type="application/json">(.*?)</script>', html, re.S)
    if not m:
        return html
    d = json.loads(m.group(1))
    bloc = _bloc(d)
    if not bloc:
        return html
    html = re.sub(re.escape(DEBUT) + r".*?" + re.escape(FIN), "", html, flags=re.S)
    i = html.rfind("</body>")
    html = html[:i] + bloc + html[i:] if i >= 0 else html + bloc
    # JSON-LD : les ports deviennent l'entité principale de la WebPage.
    for b in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            noeud = json.loads(b.group(1))
        except ValueError:
            continue
        if isinstance(noeud, dict) and noeud.get("@type") == "WebPage":
            noeud["mainEntity"] = {"@type": "ItemList", "name": "Ports du Léman",
                                   "numberOfItems": len(d.get("ports", [])), "itemListElement": _ld(d)}
            neuf = json.dumps(noeud, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
            html = html[:b.start(1)] + neuf + html[b.end(1):]
            break
    return html


if __name__ == "__main__":
    import sys
    chemin = sys.argv[1]
    t = open(chemin, encoding="utf-8").read()
    open(sys.argv[2] if len(sys.argv) > 2 else chemin, "w", encoding="utf-8").write(poser(t))

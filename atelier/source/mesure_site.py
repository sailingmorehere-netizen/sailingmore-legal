#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Mesure d'audience : la balise Umami, posée par la chaîne du site (tâche 88, 03/12/2026).

Un seul écrivain, un seul réglage : `projets/sailingmore/mesure.json`. Tant que `script` et
`website_id` sont vides, aucune page ne charge quoi que ce soit (et un ancien bloc est retiré).

- Préproduction exclue : `data-domains` ne laisse Umami compter que sur les noms d'hôte listés.
- Garde : rien n'est posé tant que `confidentialite.html` affirme qu'aucune audience n'est mesurée.
- La CSP (`.htaccess`) n'est pas touchée ici : sans autorisation, le navigateur bloque la balise.

    python3 scripts/mesure_site.py           # passe sur le site de la copie
    python3 scripts/mesure_site.py --essai   # contrôle la passe sur un faux site temporaire
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
from html import escape
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SITE = RACINE / "projets" / "sailingmore" / "site"
REGLAGE = RACINE / "projets" / "sailingmore" / "mesure.json"

_DEBUT, _FIN = "<!--sm-mesure-->", "<!--/sm-mesure-->"
_BLOC = re.compile(re.escape(_DEBUT) + r".*?" + re.escape(_FIN), re.S)
_UUID = re.compile(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\Z", re.I)
# Les phrases de la page de confidentialité qui deviendraient fausses le jour de l'activation.
_DEMENTI = re.compile(r"pas de mesure d'audience|ni mesure d'audience|no audience measurement|no analytics", re.I)


def reglage(chemin: Path = REGLAGE) -> dict:
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else {}


def bloc(r: dict) -> str:
    """La balise à poser, ou « » tant que le réglage est vide. Un réglage à moitié faux lève."""
    script, ident = r.get("script", "").strip(), r.get("website_id", "").strip()
    if not script and not ident:
        return ""
    if not script.startswith("https://") or not _UUID.match(ident):
        raise ValueError("mesure.json : `script` doit commencer par https:// et `website_id` être l'UUID d'Umami")
    domaines = ",".join(r.get("domaines") or ["sailingmore.fr"])
    return (f'{_DEBUT}<script defer src="{escape(script)}" data-website-id="{escape(ident)}" '
            f'data-domains="{escape(domaines)}"></script>{_FIN}')


def _confidentialite_dement(site: Path) -> bool:
    f = site / "confidentialite.html"
    if not f.is_file():
        return True      # pas de page de confidentialité : on ne mesure pas
    texte = " ".join(f.read_text(encoding="utf-8").replace("’", "'").split())
    return bool(_DEMENTI.search(texte))


def passer(site: Path = SITE, r: dict | None = None) -> dict:
    """Pose (ou retire) la balise avant `</head>` de toutes les pages. Idempotent."""
    balise = bloc(reglage() if r is None else r)
    etat = "posée" if balise else "inactive (mesure.json vide)"
    if balise and _confidentialite_dement(site):
        balise, etat = "", "REFUSÉE : confidentialite.html dit encore qu'aucune audience n'est mesurée"
    vues = changees = 0
    for f in site.rglob("*.html"):
        if f.name.startswith("_"):
            continue
        avant = f.read_text(encoding="utf-8", errors="surrogateescape")
        html = _BLOC.sub("", avant)
        if balise and "</head>" in html and 'http-equiv="refresh"' not in html:
            html = html.replace("</head>", balise + "</head>", 1)
            vues += 1
        if html != avant:
            f.write_text(html, encoding="utf-8", errors="surrogateescape")
            changees += 1
    return {"etat": etat, "pages_mesurees": vues, "fichiers_changes": changees}


def essai() -> None:
    r = {"script": "https://stats.example.org/script.js",
         "website_id": "00000000-0000-4000-8000-000000000000", "domaines": ["sailingmore.fr"]}
    with tempfile.TemporaryDirectory(dir=RACINE) as d:
        s = Path(d)
        (s / "de").mkdir()
        page = "<html><head><title>x</title></head><body></body></html>"
        for p in ("index.html", "de/index.html"):
            (s / p).write_text(page, encoding="utf-8")
        conf = s / "confidentialite.html"
        conf.write_text(page.replace("<body>", "<body>pas de mesure d'audience\n"), encoding="utf-8")
        assert passer(s, r)["pages_mesurees"] == 0, "la garde de confidentialité doit refuser"
        conf.write_text(page, encoding="utf-8")
        assert passer(s, r)["pages_mesurees"] == 3
        assert passer(s, r)["fichiers_changes"] == 0, "idempotence"
        h = (s / "de/index.html").read_text(encoding="utf-8")
        assert h.count("data-website-id") == 1 and 'data-domains="sailingmore.fr"' in h
        assert passer(s, {})["fichiers_changes"] == 3
        assert (s / "index.html").read_text(encoding="utf-8") == page, "retrait complet"
    try:
        bloc({"script": "http://x/script.js", "website_id": "abc"})
    except ValueError:
        pass
    else:
        raise AssertionError("un réglage faux doit lever")
    print("essai : OK")


if __name__ == "__main__":
    if "--essai" in sys.argv:
        essai()
    else:
        print(passer())

#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""La famille `stages` au design D5 (maquettes pub/d5/stages-V2.html et ecole-V2.html) : stages, pages
d'école, liste des écoles, comparatifs, team building, références.

Passe appelée par `accueil_site.sortir_le_site` après la dernière écriture de ces pages, AVANT la passe
`langues` (les copies /xx/ reprennent alors le parti français) et avant le découpage et le sitemap.
Les générateurs gardent données, classements, textes, adresses et scripts ; la mise en page de la page
reste, seule la forme change (charte : « ajuste la page existante »).

- Valeurs, feuille, icônes, barre et pied : `tete_page.peau()`.
- Le questionnaire d'arrivée des stages devient le premier bloc de la page (règle du 02/12/2026).
- Idempotente : une page déjà habillée voit seulement la feuille de la famille rafraîchie.

    python3 scripts/peau_d5_stages.py [dossier]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tete_page  # noqa: E402
from peau_d5_cours import _BARRE  # noqa: E402
from peau_d5_langues import _propre, peau_seule  # noqa: E402

# Les mêmes motifs que la famille `stages` de `verifie_peau_d5.py`.
MOTIFS = ("stages.html", "comparatif-stages.html", "team-building.html", "comparatif-team-building.html",
          "ecole-*.html", "ecoles.html", "references.html")

CSS = """
html[data-peau] body{font-variant-numeric:tabular-nums}
html[data-peau] [hidden]{display:none!important}
html[data-peau] .entete svg.ic{width:17px;height:17px}
html[data-peau] .entete .nav .sous-page svg.ic{width:13px;height:13px}
html[data-peau] main h1{font-size:clamp(30px,5.6vw,54px);max-width:22ch;line-height:1.1;color:var(--encre);
  text-transform:none;text-wrap:balance}
html[data-peau] main .chapo{font-size:17.5px;max-width:62ch;color:var(--texte)}
html[data-peau] main h2{color:var(--encre);text-transform:none;letter-spacing:-.035em}
html[data-peau] main a.retour{font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;
  color:var(--etiquette);text-decoration:none}
html[data-peau] main table{border-collapse:collapse;width:100%;font-size:14.5px}
html[data-peau] main th{text-align:left;font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;
  color:var(--etiquette);border-bottom:2px solid var(--encre);padding:.6rem .5rem;background:var(--blanc)}
html[data-peau] main td{border-bottom:1px solid var(--filet);padding:.7rem .5rem;vertical-align:top}
html[data-peau] main section.une{border:1.5px solid var(--encre);border-radius:0;padding:1.1rem 1.2rem;margin:0 0 1.6rem;
  background:var(--blanc)}
html[data-peau] main section.une[hidden]{display:none}
html[data-peau] main p.pied{display:block;border:0;padding:0;margin:1rem 0;font-size:13.5px;color:var(--etiquette);
  max-width:68ch}
html[data-peau] main select,html[data-peau] main input{background:var(--blanc);color:var(--encre);
  border:1.5px solid var(--filet);border-radius:2px}

/* Le questionnaire d'arrivée : premier bloc après la barre, environ 70 % de l'écran, dans le flux. */
html[data-peau] .qs{position:static;height:auto;min-height:70vh;min-height:70dvh;max-width:none;margin:0 0 2rem;
  border:0;border-top:3px solid var(--encre);border-bottom:1.5px solid var(--filet);border-radius:0;box-shadow:none;
  background:var(--bande);padding:1rem 1.1rem 1.2rem;overflow:visible;z-index:auto;animation:none}
html[data-peau] .qs[hidden]{display:none}
html[data-peau] .qs-c{overflow:visible}
html[data-peau] body.qs-ouvert{padding-bottom:0}
"""

_FAMILLE = re.compile(r'<style id="peau-d5-stages">.*?</style>', re.S)
_STYLE_BLOC = re.compile(r"<style\b[^>]*>(?:(?!</style>).)*</style>", re.S)
_AVIS = re.compile(r"(<!--avis-debut-->)\s*<style>.*?</style>", re.S)
_QS = re.compile(r'<section class="qs" id="qs"[^>]*></section>')
_MAIN = re.compile(r"<main\b[^>]*>")
ACTIFS = {"stages.html": "Stages de voile", "team-building.html": "Team building à la voile",
          "comparatif-team-building.html": "Comparatif team building", "references.html": "Références"}


def _feuille() -> str:
    return f'<style id="peau-d5-stages">{CSS}</style>'


def _barre(ancienne: str, chemin: str) -> str:
    """La barre D5 du socle ; de l'ancienne on garde le sélecteur de langue."""
    import site_blocks  # noqa: PLC0415
    adresses = {titre: fichier for fichier, titre, _ in site_blocks.MENU_PAGES}
    lg = re.search(r'<div class="lg">.*?</div>', ancienne, re.S)
    boutons = re.search(r'<div class="langues" id="langues"[^>]*>.*?</div>', ancienne, re.S)
    actif = ACTIFS.get(chemin, "Stages de voile")
    return tete_page.peau().entete(adresses, (lg[0] if lg else "") + (boutons[0] if boutons else ""),
                                   ("stages.html", "<span>Stages de voile</span>"), actif=actif)


def _questionnaire_en_tete(html: str) -> str:
    panneau, principal = _QS.search(html), _MAIN.search(html)
    if not panneau or not principal or html.startswith(panneau[0], principal.end()):
        return html
    html = html[:panneau.start()] + html[panneau.end():]
    fin = _MAIN.search(html).end()
    return html[:fin] + panneau[0] + html[fin:]


def habiller(html: str, chemin: str) -> str:
    """Une page de la famille, de l'ancienne peau à la peau D5."""
    P = tete_page.peau()
    if P.MARQUE_D5 in html:
        return _questionnaire_en_tete(_FAMILLE.sub(lambda m: _feuille(), html, count=1))
    # l'ancienne pastille de langue et l'ancien bandeau rouge : la feuille du socle les remplace
    html = _STYLE_BLOC.sub(lambda m: "" if "La langue : une pastille" in m[0] else m[0], html)
    html = _AVIS.sub(r"\1", html)
    barre = _BARRE.search(html)
    ancienne = barre[0] if barre else ""
    html = peau_seule(html)
    # peau_seule écrit une barre aux adresses absolues, sans page courante : celle de la famille la remplace
    neuve = _barre(ancienne, chemin)
    if barre:
        html = _BARRE.sub(lambda m: neuve, html, count=1)
    else:
        html = html.replace(P.SPRITE, P.SPRITE + neuve, 1)
    # les scripts sortis des pages (stages-app.js) nomment encore l'icône « voilier »
    alias = P._symboles([("voilier", P.ICONES["sailboat"])])
    html = html.replace(P.SPRITE, P.SPRITE + alias, 1)
    html = html.replace("</head>", _feuille() + "</head>", 1)
    return _questionnaire_en_tete(_propre(html))


def pages(site: Path = tete_page.SITE) -> list[Path]:
    return sorted({f for motif in MOTIFS for f in site.glob(motif)})


def passer(site: Path = tete_page.SITE) -> dict:
    vues = pages(site)
    touchees = 0
    for f in vues:
        avant = f.read_text(encoding="utf-8")
        apres = habiller(avant, f.name)
        if apres != avant:
            f.write_text(apres, encoding="utf-8")
            touchees += 1
    return {"vues": len(vues), "touchees": touchees}


if __name__ == "__main__":
    print(passer(Path(sys.argv[1]) if len(sys.argv) > 1 else tete_page.SITE))

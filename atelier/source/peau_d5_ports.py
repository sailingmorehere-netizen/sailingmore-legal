#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""La famille `ports` au design D5, parti « la fiche » (tâche 85, Design D5 — Ports et escales).

Les fiches : encadré sous la carte, services en cases chiffrées, tableaux, puis les autres ports. Les trois
pages d'outil gardent la même peau : `ports.html` et `ports/index.html` à plat comme un tableau,
`ports/escale.html` en intention (une question, puis la liste).

`habiller()` est le seul habillage de la famille : les trois générateurs (ports_fiches, ports_escale,
_generer_ports) l'appellent avant d'écrire, et `passer()` l'applique aux pages déjà écrites. Contenu,
données, adresses et <head> de référencement (titre, description, robots, canonical, hreflang, JSON-LD)
ne sont pas touchés. Valeurs, feuille, icônes, barre et pied : `tete_page.peau()`. Idempotent.

    python3 scripts/peau_d5_ports.py [dossier]
"""
from __future__ import annotations

import html as H
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tete_page  # noqa: E402
from peau_d5_cours import _ANCIENNES, _COPY, _SCRIPT, _STYLE, _racine_css  # noqa: E402

FEUILLE = "/ports/fiches.css?v=d6"

# Ce que les trois mises en page partagent. La barre ne colle pas : c'est le bandeau « en construction »
# qui reste en haut, comme sur ces pages jusqu'ici.
CSS_COMMUN = """
[hidden]{display:none!important}
html[data-peau] .entete{position:static}
.nav a[aria-current]{color:var(--encre);font-weight:750}
html[data-peau] .pl-langues{justify-content:flex-end;padding:.6rem 1.3rem 0}
html[data-peau] .pl-langues button{font:inherit;font-size:12px;font-weight:700;color:var(--texte);background:var(--blanc);
  border:1.5px solid var(--filet);border-radius:2px;padding:.3rem .55rem}
html[data-peau] .pl-langues button[aria-pressed="true"]{background:var(--blanc);border-color:var(--encre);color:var(--encre)}
a{text-underline-offset:3px}
p.pied{display:block;border-top:1.5px solid var(--filet);padding:1rem 0 0;margin-top:2.4rem;font-size:12.5px;color:var(--etiquette)}
"""

# Les fiches et leur sommaire : la feuille `ports/fiches.css`, écrite d'ici (20 000 pages la partagent).
CSS_FICHES = """
main{max-width:860px;margin:0 auto;padding:1.4rem 1.3rem 3rem;overflow-wrap:break-word}
nav.fil{font-size:12.5px;color:var(--etiquette);margin-bottom:1rem}
nav.fil a{color:var(--etiquette)}
h1{margin:.3rem 0 .5rem}
.sous{font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--etiquette);margin:0 0 1.4rem}
h2{font-size:20px;margin:2.4rem 0 .6rem;padding-top:.9rem;border-top:3px solid var(--encre)}
h2 .sous{margin-left:.4rem}
p[data-chapo]{font-size:17px;max-width:68ch;margin:1.6rem 0 0}
table{width:100%;border-collapse:collapse;font-size:14.5px}
th,td{text-align:left;padding:.6rem .5rem;border-bottom:1px solid var(--filet);vertical-align:top;overflow-wrap:anywhere}
th{width:40%;font-weight:600;color:var(--etiquette)}
ul{list-style:none;padding:0;margin:0}
li{padding:.55rem 0;border-bottom:1px solid var(--filet);color:var(--texte)}
li a{font-weight:650}
.pos{font-variant-numeric:tabular-nums;color:var(--encre)}
.carte{display:block;width:100%;height:clamp(260px,44vh,400px);border:1.5px solid var(--filet);background:var(--bande)}
.carte-panneau{border-top:3px solid var(--encre);background:var(--bande);padding:.9rem 1.1rem;margin-top:.8rem}
.carte-panneau p{margin:0;line-height:1.4}
.carte-panneau .cp1{font-weight:700;font-size:16px;letter-spacing:-.02em;color:var(--encre)}
.carte-panneau .cp2{font-size:13.5px;margin-top:.15rem}
.carte-panneau .cp4{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:.5rem;margin-top:.8rem}
.carte-panneau .cp4:empty{display:none}
.carte-panneau .sv{display:block;background:var(--blanc);border:1.5px solid var(--filet);padding:.6rem .7rem;
  font-size:15px;font-weight:750;color:var(--encre)}
.sv::before,.legende .pt{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--c);margin-right:6px}
.sv::before{content:""}
.carte-panneau .cp3{font-size:13.5px;margin-top:.8rem}
.carte-panneau .cp3 a{white-space:nowrap}
.carte-bloc{position:relative}
.carte-zoom{position:absolute;top:10px;left:10px;z-index:5;display:flex;flex-direction:column;gap:6px}
.carte-z{width:44px;height:44px;display:grid;place-items:center;padding:0;cursor:pointer;
  font:700 22px/1 ui-sans-serif,system-ui,'Helvetica Neue',Arial,sans-serif;color:var(--encre);
  background:var(--blanc);border:1.5px solid var(--filet);box-shadow:0 1px 3px rgba(11,11,12,.2)}
.carte-z:hover{border-color:var(--encre)}
.carte-z:active{background:var(--bande)}
.legende{display:flex;flex-wrap:wrap;gap:.25rem .8rem;align-items:center;font-size:11.5px;color:var(--etiquette);margin:.6rem 0 0}
.legende .pt{margin-right:-.4rem}
figure.photo-port{margin:1.4rem 0}
figure.photo-port img{display:block;max-width:100%;height:auto;border:1.5px solid var(--filet)}
figure.photo-port figcaption{font-size:12.5px;color:var(--etiquette);margin-top:.4rem}
table:has(a[href^="#pays-"]) td{text-align:right}
table:has(a[href^="#pays-"]) th{width:auto;color:var(--encre)}
h2[id^="pays-"]{font-size:16px;background:var(--bande);border-top-width:1.5px;padding:.7rem .8rem;scroll-margin-top:3rem}
@media(max-width:560px){main{padding:1.2rem .9rem 2.4rem}table{font-size:13.5px}.carte-panneau{padding:.8rem}}
"""

CSS_ESCALE = """
main{max-width:760px}
.sous{font-size:17.5px;font-weight:400;letter-spacing:0;text-transform:none;color:var(--texte);max-width:54ch}
.demande{border-top:3px solid var(--encre);background:var(--bande);padding:1.1rem}
label{display:block;font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--etiquette);margin-bottom:.4rem}
input[type=search],input[type=number]{width:100%;font:inherit;color:var(--encre);background:var(--blanc);border:1.5px solid var(--filet);
  border-radius:2px;padding:.8rem}
input:focus{outline:2px solid var(--bleu);outline-offset:1px}
button{cursor:pointer;font:inherit;font-size:13.5px;font-weight:650;color:var(--encre);background:var(--blanc);
  border:1.5px solid var(--filet);border-radius:2px;min-height:40px;padding:.5rem 1rem}
button:hover{border-color:var(--bleu)}
button.prim{background:var(--encre);border-color:var(--encre);color:var(--blanc)}
.ligne,.puces{display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.7rem}
.puce[aria-pressed=true]{border-color:var(--bleu);color:var(--bleu)}
details{margin-top:.9rem}
summary{cursor:pointer;font-size:13.5px;font-weight:650}
.opt{display:grid;grid-template-columns:1fr 1fr;gap:.8rem;margin-top:.7rem}
@media(max-width:560px){.opt{grid-template-columns:1fr}}
.exemples{margin:1rem 0 0;font-size:13.5px}
.exemples a{display:inline-block;margin-right:.8rem}
#zone{display:none;margin-top:1.4rem}
#zone.on{display:block}
.radar{width:100%;max-width:420px;margin:0 auto;display:block;touch-action:manipulation}
.radar text{fill:var(--etiquette);font-size:11px;font-family:inherit}
.radar .ring,.radar .axe{fill:none;stroke:var(--filet);stroke-width:1.5}
.radar .pt{fill:var(--etiquette);cursor:pointer}
.radar .pt.proche{fill:var(--bleu)}
.radar .moi{fill:var(--encre)}
.etat{font-weight:650;color:var(--encre);margin:1.4rem 0 .4rem}
.res{border-top:3px solid var(--encre)}
.res li{padding:.8rem 0}
.res .tete{display:flex;justify-content:space-between;align-items:baseline;gap:.7rem}
.res .nom{font-size:16px;font-weight:700}
.res .dist{font-weight:800;color:var(--encre);white-space:nowrap}
.res .meta{font-size:13.5px;color:var(--etiquette);margin-top:.15rem}
.res .svc{display:flex;gap:.35rem;flex-wrap:wrap;margin-top:.5rem}
.res .svc span{font-size:12px;border:1.5px solid var(--filet);padding:.1rem .5rem}
.note{font-size:12.5px;color:var(--etiquette);border-top:1.5px solid var(--filet);padding-top:.9rem;margin-top:1.8rem}
"""

CSS_PORTS = """
.page{max-width:1100px;margin:0 auto;padding:1.8rem 1.3rem 2.4rem}
h1{margin:0 0 1.2rem}
.page .filet{display:none}
h2{font-size:20px;margin:2.4rem 0 .8rem;padding-top:.9rem;border-top:3px solid var(--encre)}
input,select,button{font:inherit;font-size:14.5px;color:var(--encre);background:var(--blanc);border:1.5px solid var(--filet);
  border-radius:2px;min-height:40px;padding:.5rem .7rem;min-width:0}
button{cursor:pointer;font-weight:650}
button:hover{border-color:var(--bleu)}
.barre{display:flex;gap:.6rem;flex-wrap:wrap}.barre input{flex:1 1 14rem}
ul.liste{list-style:none;padding:0;margin:1rem 0}
ul.liste li{display:flex;gap:.8rem;justify-content:space-between;flex-wrap:wrap;padding:.6rem 0;border-bottom:1px solid var(--filet)}
ul.liste li.joue{cursor:pointer}
ul.liste li.joue:hover{background:var(--bande)}
.meta{font-size:13.5px;color:var(--etiquette)}
.dist{display:grid;grid-template-columns:1fr 1fr;gap:.6rem}
#res{font-size:20px;font-weight:800;letter-spacing:-.02em;margin-top:.8rem}
p.pied a{color:var(--etiquette)}
.modes{display:flex;gap:.4rem;margin-top:1rem}
.modes button.on{border-color:var(--encre);color:var(--encre);box-shadow:none;background:var(--bande)}
#carte-wrap{position:relative;margin-top:1rem}
#carte{display:block;width:100%;height:auto;background:var(--bande);border:1.5px solid var(--filet);cursor:grab;touch-action:none}
#carte.pan{cursor:grabbing}
#carte-nav{position:absolute;top:.5rem;right:.5rem;display:flex;flex-direction:column;gap:.25rem}
#carte-nav button{width:40px;padding:0;font-size:1.1rem;line-height:1}
#carte-aide,#carte-inf{position:absolute;left:.6rem;font-size:12px;color:var(--encre);background:var(--blanc);
  border:1.5px solid var(--filet);padding:.2rem .5rem;pointer-events:none}
#carte-aide{bottom:.5rem}
#carte-inf{top:.5rem}
#carte-nom{position:absolute;z-index:4;transform:translate(-50%,-150%);background:var(--encre);color:var(--blanc);
  padding:.22rem .5rem;font-size:12px;line-height:1.25;white-space:nowrap;pointer-events:none}
#carte-google{width:100%;height:min(70vh,28rem);border:1.5px solid var(--filet);color:var(--encre)}
#fiche{position:absolute;z-index:3;left:.6rem;bottom:.6rem;max-width:min(21rem,78%);background:var(--blanc);
  border:1.5px solid var(--encre);padding:.7rem .8rem .6rem;font-size:13.5px}
#fiche h3{margin:0 1.8rem .2rem 0;font-size:16px;letter-spacing:-.02em}
#fiche p{margin:.15rem 0}
#fiche p.fp{color:var(--etiquette)}
#fiche-x{position:absolute;top:0;right:0;min-height:32px;border:0;font-size:1.25rem;line-height:1;padding:.2rem .5rem}
#ports-statique{max-width:1100px;margin:0 auto;padding:0 1.3rem 3rem}
#ports-statique table{border-collapse:collapse;width:100%;font-size:14.5px}
#ports-statique caption{text-align:left;font-size:12.5px;color:var(--etiquette);padding-bottom:.4rem}
#ports-statique th,#ports-statique td{text-align:left;border-bottom:1px solid var(--filet);padding:.45rem .5rem}
#ports-statique thead th{font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--etiquette);border-bottom:2px solid var(--encre)}
#ports-statique tbody th{font-weight:600}
#ports-statique td{text-align:right}
#ports-statique h3{font-size:16px;letter-spacing:-.02em;background:var(--bande);padding:.5rem .7rem;margin:1.2rem 0 .4rem}
#ports-statique ul{columns:3 12rem;padding-left:1rem;margin:.2rem 0}
@media(max-width:34rem){.dist{grid-template-columns:1fr}.page{padding:1.4rem .9rem 2rem}#ports-statique{padding:0 .9rem 2rem}}
"""

_AVIS_STYLE = re.compile(r"(<!--avis-debut-->)<style>.*?</style>", re.S)
_VIEUX_COURRIEL = re.compile(r'<a href="mailto:[^"@]+@sailingmore\.fr">Signalez-la</a>')
_H1 = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)
_ANCIEN_ENTETE = re.compile(r'<header><a (?:class="mark" )?href="/ports\.html">.*?</header>\n?', re.S)
MARQUE = tete_page.peau().MARQUE_D5
_cache: dict = {}


def feuille() -> str:
    """`ports/fiches.css` : les valeurs et la feuille du socle, puis les règles des fiches."""
    return ("/* © 2026 Sailing More. Écrit par scripts/peau_d5_ports.py : ne pas retoucher à la main. */\n"
            + _racine_css() + tete_page.peau().CSS + CSS_COMMUN + CSS_FICHES)


def sans_style_avis(html: str) -> str:
    """Le bandeau « en construction » garde texte et script ; son habillage est celui du socle."""
    return _AVIS_STYLE.sub(r"\1", html)


def _haut() -> str:
    """Le sprite (les seules icônes de la barre) et la barre D5 du socle, liens depuis la racine."""
    if "haut" not in _cache:
        import site_blocks  # noqa: PLC0415
        P = tete_page.peau()
        adresses = {titre: fichier for fichier, titre, _ in site_blocks.MENU_PAGES}
        barre = P.entete(adresses, "", ("stages.html", "<span>Stages de voile</span>"), prefixe="/",
                         actif="Ports du monde")
        noms = sorted(set(re.findall(r'href="#i-([\w-]+)"', barre)))
        _cache["haut"] = P._symboles((n, P.ICONES[n]) for n in noms) + barre
    return _cache["haut"]


def _courriel(html: str) -> str:
    """Les fiches d'avant le 27/11 portent une adresse en clair : mécanisme `a.courriel`, comme les autres."""
    if not _VIEUX_COURRIEL.search(html):
        return html
    import ports_fiches  # noqa: PLC0415
    nom = H.escape(H.unescape(_H1.search(html)[1]), quote=True)
    lien = ('<a class="courriel" href="/contact.html" data-a="hello" data-b="sailingmore.fr" '
            f'data-sujet="Signalement fiche port — {nom}">Signalez-la</a>')
    html = _VIEUX_COURRIEL.sub(lambda _: lien, html)
    return html.replace("</main>", ports_fiches.SCRIPT_COURRIEL + "\n</main>", 1)


def habiller(html: str, rel: str) -> str:
    """Une page de la famille, de l'ancienne peau à la peau D5. `rel` : chemin relatif au site."""
    P = tete_page.peau()
    html = sans_style_avis(_COPY.sub("", html))      # le pied du socle porte déjà le ©
    if P.MARQUE_D5 in html:
        return html
    carte, escale = rel == "ports.html", rel == "ports/escale.html"
    html = "".join(m if i % 2 else _STYLE.sub("", m) for i, m in enumerate(_SCRIPT.split(html)))
    html = re.sub(r'<meta name="theme-color"[^>]*>', "", html)
    html = re.sub(r"<html\b([^>]*)>", lambda m: f"<html{m[1]} {P.REPERE}>", html, count=1)
    html = re.sub(r'href="/ports/fiches\.css(?:\?v=\w+)?"', f'href="{FEUILLE}"', html)
    tete = f'{P.MARQUE_D5}<meta name="theme-color" content="{P.VALEURS["blanc"]}">'
    if carte:
        tete += f'<style id="peau-d5">{_racine_css()}{P.CSS}{CSS_COMMUN}{CSS_PORTS}</style>'
        html = html.replace('<a class="retour" href="/">← Sailing More</a>\n', "", 1)
        html = re.sub(r'<section id="ports-statique" style="[^"]*">', '<section id="ports-statique">', html, count=1)
        html = html.replace('<table style="border-collapse:collapse;font-size:.85rem"><caption style="text-align:left;padding-bottom:.4rem">',
                            "<table><caption>", 1)
    elif escale:
        if FEUILLE not in html:
            tete += f'<link rel="stylesheet" href="{FEUILLE}">'
        tete += f'<style id="peau-d5">{CSS_ESCALE}</style>'
    html = html.replace("</head>", tete + "</head>", 1)
    html = _ANCIEN_ENTETE.sub("", html, count=1)
    html = re.sub(r"<body\b[^>]*>", lambda m: m[0] + _haut(), html, count=1)
    if "</main>" in html:
        html = _courriel(html)
        html = html.replace("</main>", "</main>\n" + P.pied("/"), 1)
    else:
        fin = html.rfind("</body>")
        html = html[:fin] + P.pied("/") + "\n" + html[fin:]
    for ancienne, nom in _ANCIENNES.items():
        html = re.sub(ancienne, P.VALEURS[nom], html, flags=re.I)
    if not carte:          # les points de la carte d'une fiche : encre et gris du socle
        html = re.sub("#0a1a2b", P.VALEURS["encre"], html, flags=re.I)
        html = re.sub("#9db2c6", P.VALEURS["etiquette"], html, flags=re.I)
    return html


def pages(site: Path) -> list[Path]:
    """Les mêmes motifs que la famille `ports` de `verifie_peau_d5.py`."""
    return [p for p in [site / "ports.html"] if p.exists()] + sorted((site / "ports").glob("*.html"))


def passer(site: Path = tete_page.SITE) -> dict:
    vues = pages(site)
    touchees = 0
    for f in vues:
        avant = f.read_text(encoding="utf-8")
        apres = habiller(avant, f.relative_to(site).as_posix())
        if apres != avant:
            f.write_text(apres, encoding="utf-8")
            touchees += 1
    if (site / "ports").is_dir():
        css, cible = feuille(), site / "ports" / "fiches.css"
        if not cible.exists() or cible.read_text(encoding="utf-8") != css:
            cible.write_text(css, encoding="utf-8")
    return {"vues": len(vues), "touchees": touchees}


if __name__ == "__main__":
    print(passer(Path(sys.argv[1]) if len(sys.argv) > 1 else tete_page.SITE))

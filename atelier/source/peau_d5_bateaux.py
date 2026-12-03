#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""La famille `bateaux` au design D5 (tâche 83 de la liste de reprise).

Partis de CHARTE-D5.md : « la fiche » (fiches, page des neuf supports, boat-diagram) ; les deux listes
(sommaire des fiches, équivalences) prennent « le tableau ».

Passe appelée par `accueil_site.sortir_le_site`, après la dernière écriture de ces pages et avant le
sitemap, sur le modèle de `peau_d5_cours` : les générateurs gardent contenu, dessins, images, liens et
<head> de référencement ; cette passe ne change que l'habillage.

- Valeurs, feuille, icônes, barre et pied : `tete_page.peau()`. Ici, des règles de mise en page écrites
  avec les variables tirées de `VALEURS`.
- Les chiffres clés d'une fiche sont relus dans son tableau de cotes (cotes sourcées seulement), dans
  chaque langue déjà publiée : aucun texte ni chiffre ajouté.
- Idempotente : une page déjà habillée (`MARQUE_D5`) est laissée telle quelle.

    python3 scripts/peau_d5_bateaux.py [dossier]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tete_page  # noqa: E402
from peau_d5_cours import (_ANCIENNES, _BARRE, _COPY, _MER, _MER_HAUT, _SCRIPT, _SCRIPT_MENU,  # noqa: E402
                           _SPRITE, _racine_css)

# Les mêmes motifs que la famille `bateaux` de `verifie_peau_d5.py`.
MOTIFS = ("bateaux.html", "boat-diagram.html", "equivalences.html", "equivalences-apercu.html", "bateaux/*.html")

COMMUN = """
:root{--h-entete:calc(var(--avis-top,6rem) + 1.6rem)}
[hidden]{display:none!important}
[id]{scroll-margin-top:calc(var(--h-entete) + .8rem)}
"""

# Fiches (la fiche : chiffres, texte, tableau, puis les autres) et sommaire (le tableau).
FICHES = """
.page{max-width:1100px;margin:0 auto;padding:2.2rem 1.3rem 3rem}
.page h1{margin:.8rem 0 1.2rem}
.page h2{font-size:21px;border-top:3px solid var(--encre);padding-top:.9rem;margin:2.2rem 0 .8rem}
.page p{max-width:68ch}
.page a{color:var(--encre);text-underline-offset:3px;text-decoration-color:var(--filet);text-decoration-thickness:1.5px}
.page a:hover{color:var(--bleu);text-decoration-color:var(--bleu)}
a.retour{font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--etiquette);text-decoration:none}
.page .nombres{margin:0 0 1.6rem;grid-template-columns:repeat(auto-fit,minmax(180px,1fr))}
.page .nombre:first-child b{color:var(--bleu)}
table{width:100%;border-collapse:collapse;border-top:2px solid var(--encre)}
th,td{text-align:left;padding:.7rem .6rem .7rem 0;border-bottom:1px solid var(--filet);vertical-align:top;font-size:15px;overflow-wrap:anywhere}
th{width:34%;font-size:11.5px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--etiquette);padding-top:.85rem}
.page .src,.d{color:var(--etiquette);font-size:12.5px;line-height:1.45}
.page ul.src{list-style:none;padding:0;margin:.35rem 0 0}
.page ul.src li{font-size:12px;border:0;padding:.1rem 0;display:block}
.page .src a{color:var(--etiquette)}
q{quotes:none}
figure{margin:1.4rem 0;max-width:46rem}
figure img{display:block;max-width:100%;height:auto;border:1.5px solid var(--filet)}
figcaption{color:var(--etiquette);font-size:12px;margin-top:.35rem}
.page h2~ul:not(.src){list-style:none;padding:0;margin:0}
.page h2~ul:not(.src)>li{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;padding:.55rem .4rem;border-bottom:1px solid var(--filet)}
.page h2~ul:not(.src)>li:hover{background:var(--bande)}
.page h2~ul:not(.src)>li>.d{white-space:nowrap;text-align:right}
main[data-liste] h2{border-top:2px solid var(--encre);background:var(--bande);padding:.55rem .6rem;margin:1.8rem 0 0;font-size:16px;letter-spacing:-.02em}
main[data-liste] p.d a{display:inline-block;padding:.2rem 0}
hr{border:0;border-top:1px solid var(--filet);margin:2.4rem 0 1rem}
@media (max-width:640px){
  .page{padding:1.4rem .9rem 2.4rem}
  table,tbody,tr,th,td{display:block;width:100%}
  th{border:0;padding:.7rem 0 0}
  td{padding:.2rem 0 .7rem}
}
"""

# Les correspondances de diplômes : le tableau.
EQUIVALENCES = """
.page{max-width:1100px;margin:0 auto;padding:2.2rem 1.3rem 3rem}
.page h1{margin:.4rem 0 1rem}
.filtres{display:grid;grid-template-columns:1fr 1fr;gap:.6rem;margin:0 0 1rem}
.filtres label{display:flex;flex-direction:column;gap:.25rem;font-size:11.5px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--etiquette)}
.filtres select{font:inherit;font-size:15px;min-height:44px;padding:.4rem .5rem;background:var(--blanc);color:var(--encre);border:1.5px solid var(--filet);border-radius:2px}
.compte{font-size:13px;color:var(--etiquette)}
.vide{background:var(--bande);border-top:3px solid var(--encre);padding:.9rem 1.1rem;margin:1rem 0}
table.eq{width:100%;border-collapse:collapse;font-size:14.5px}
table.eq th{text-align:left;font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--etiquette);border-bottom:2px solid var(--encre);padding:.6rem .5rem}
table.eq td{border-bottom:1px solid var(--filet);padding:.65rem .5rem;vertical-align:top}
.ref{font-weight:750}
.niv{display:block;color:var(--etiquette);font-size:13px}
.badge{display:inline-block;margin-left:.4rem;padding:0 .35rem;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;border:1.5px solid var(--encre)}
.bas-page{font-size:13px;color:var(--etiquette);margin-top:2rem}
.lien-stages{display:inline-block;margin-top:1rem}
@media (max-width:640px){
  .page{padding:1.4rem .9rem 2.4rem}
  .filtres{grid-template-columns:1fr}
  table.eq thead{display:none}
  table.eq,table.eq tbody,table.eq tr,table.eq td{display:block;width:100%}
  table.eq tr{background:var(--bande);border-top:3px solid var(--encre);margin:0 0 .8rem;padding:.4rem 0}
  table.eq td{border:0;padding:.35rem .7rem}
  table.eq td::before{content:attr(data-l);display:block;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--etiquette)}
}
"""

# Après les règles propres des deux pages de dessins, gardées telles que leur générateur les a écrites.
DESSINS = """
.page{max-width:1100px;padding-top:2.2rem}
.bas-page{font-size:13px;color:var(--etiquette);margin-top:2rem}
.fb-lien{font-weight:650}
"""

_STYLES = re.compile(r"<style\b([^>]*)>(.*?)</style>[ \t]*\n?", re.S | re.I)
_FB = re.compile(r"<!--fiches-bateaux-->.*?<!--/fiches-bateaux-->", re.S)
_MAIN = re.compile(r'(<main class="page" id="fiche"[^>]*>)(.*?)(</main>)', re.S)
_I18N = re.compile(r'(<script type="application/json" id="i18n">)(.*?)(</script>)', re.S)
_LIGNE = re.compile(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td></tr>', re.S)
_CLES = ("loa_m", "hull_length_m", "beam_m", "deplacement_kg", "draft_min_m", "lwl_m", "voilure_m2")


def chiffres(corps: str) -> str:
    """Les trois premiers chiffres clés d'une fiche, relus dans son tableau, posés sous le titre."""
    cotes = {}
    for etiquette, cellule in _LIGNE.findall(corps):
        cle = re.search(r'data-s="(\w+)"', cellule)
        if cle:
            cotes[cle[1]] = (etiquette, cellule.split("<ul")[0])
    cartes = ""
    for cle in [c for c in _CLES if c in cotes][:3]:
        etiquette, valeur = cotes[cle]
        grand, _, pieds = valeur.partition(" · ")
        cartes += (f'<div class="nombre"><b>{grand}</b><span>{etiquette}</span>'
                   + (f"<small>{pieds}</small>" if pieds else "") + "</div>")
    if not cartes:
        return corps
    return corps.replace("</h1>", f'</h1>\n<div class="nombres">{cartes}</div>', 1)


def _fiche(html: str) -> str:
    html = _MAIN.sub(lambda m: m[1] + chiffres(m[2]) + m[3], html, count=1)

    def langues(m):
        trad = json.loads(m[2])
        for t in trad.values():
            if "h" in t:
                t["h"] = chiffres(t["h"])
        return m[1] + json.dumps(trad, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + m[3]
    return _I18N.sub(langues, html, count=1)


def _css_dessins(html: str) -> str:
    """Les règles propres à la page des supports (dessins compris) : ce qui suit l'ancienne barre dans sa
    feuille. Les valeurs D5 qu'elle écrit deviennent les variables du socle."""
    for _, css in _STYLES.findall(html):
        i = css.find("\nbody{margin:0")
        if i >= 0:
            break
    else:
        raise ValueError("feuille de la page des supports introuvable")
    css = re.sub(r"(?m)^(?:body|\.pied)\{[^}]*\}\n?", "", css[i:])
    for nom, valeur in tete_page.peau().VALEURS.items():
        css = re.sub(re.escape(valeur) + r"(?![0-9a-f])", f"var(--{nom})", css, flags=re.I)
    css = re.sub(r"#fff(?![0-9a-f])", "var(--blanc)", css, flags=re.I)
    return re.sub(r"--([\w-]+):var\(--\1\);?", "", css)       # `--filet:var(--filet)` serait un cycle


def _barre(ancienne: str, prefixe: str) -> str:
    import site_blocks  # noqa: PLC0415
    P = tete_page.peau()
    adresses = {titre: fichier for fichier, titre, _ in site_blocks.MENU_PAGES}
    lg = re.search(r'<div class="lg">.*?</div>', ancienne, re.S)
    boutons = re.search(r'<div class="langues" id="langues"[^>]*>.*?</div>', ancienne, re.S)
    selecteur = (lg[0] if lg else "") + (boutons[0] if boutons else "")
    return P.entete(adresses, selecteur, ("stages.html", "<span>Stages de voile</span>"), prefixe=prefixe,
                    actif="Bateaux")


def habiller(html: str, chemin: str) -> str:
    """Une page de la famille, de l'ancienne peau à la peau D5. `chemin` : relatif à la racine du site."""
    P = tete_page.peau()
    html = _COPY.sub("", html)       # le pied du socle porte déjà le ©
    if P.MARQUE_D5 in html:
        return html
    prefixe = "/" if "/" in chemin else ""
    if chemin.startswith("bateaux/"):
        css = FICHES
        if chemin != "bateaux/index.html":
            html = _fiche(html)
    elif chemin.startswith("equivalences"):
        css = EQUIVALENCES
    else:
        css = _css_dessins(html) + DESSINS
    html = _MER.sub("", html)
    html = _MER_HAUT.sub("", html)
    # les feuilles de l'ancienne peau, jamais le contenu d'un script ni le bloc du lien vers les fiches
    gardes = _FB.findall(html)
    html = _FB.sub("<!--fb-garde-->", html)
    html = "".join(m if i % 2 else _STYLES.sub("", m) for i, m in enumerate(_SCRIPT.split(html)))
    for bloc in gardes:
        html = html.replace("<!--fb-garde-->", bloc, 1)
    html = _SCRIPT_MENU.sub("", html)
    html = _SPRITE.sub("", html).replace('"#i-voilier"', '"#i-sailboat"')
    html = _BARRE.sub(lambda m: _barre(m[0], prefixe), html, count=1)
    html = html.replace('<p class="pied">', '<p class="bas-page">')
    html = re.sub(r'<meta name="theme-color"[^>]*>', "", html)
    html = re.sub(r"<html\b([^>]*)>", lambda m: f"<html{m[1]} {P.REPERE}>", html, count=1)
    tete = (f'{P.MARQUE_D5}<meta name="theme-color" content="{P.VALEURS["blanc"]}">'
            f'<style id="peau-d5">{_racine_css()}{P.CSS}{COMMUN}{css}</style>')
    html = html.replace("</head>", tete + "</head>", 1)
    html = re.sub(r"<body\b[^>]*>", lambda m: m[0] + P.SPRITE, html, count=1)
    fin = html.rfind("</body>")
    html = html[:fin].rstrip() + "\n" + P.pied(prefixe) + "\n" + html[fin:]
    for ancienne, nom in _ANCIENNES.items():
        html = re.sub(ancienne, P.VALEURS[nom], html, flags=re.I)
        html = re.sub("%23" + ancienne[1:], "%23" + P.VALEURS[nom][1:], html, flags=re.I)
    # l'encart breton, posé par script : mêmes retouches que les cours
    html = (html.replace("#0e2338", P.VALEURS["bande"]).replace("#e8eef4;font-size", P.VALEURS["encre"] + ";font-size")
            .replace("rgba(255,255,255,.16)", P.VALEURS["filet"]))
    return html.replace("École de voile en ligne", "Sailing More")


def passer(site: Path = tete_page.SITE) -> dict:
    vues = sorted({f for motif in MOTIFS for f in site.glob(motif)})
    touchees = 0
    for f in vues:
        avant = f.read_text(encoding="utf-8")
        apres = habiller(avant, f.relative_to(site).as_posix())
        if apres != avant:
            f.write_text(apres, encoding="utf-8")
            touchees += 1
    return {"vues": len(vues), "touchees": touchees}


if __name__ == "__main__":
    print(passer(Path(sys.argv[1]) if len(sys.argv) > 1 else tete_page.SITE))

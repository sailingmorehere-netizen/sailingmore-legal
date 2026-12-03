#!/usr/bin/env python3
"""Passe d'accessibilité (tâche 90, WCAG 2.2 AA) : lien d'évitement, focus visible, cibles de 24 px,
hiérarchie de titres. Source unique de ces quatre points ; idempotente, après toutes les peaux.

    python3 scripts/accessibilite_site.py [dossier]

Revenir en arrière : retirer l'appel dans `accueil_site.sortir_le_site` et dans `ports_fiches.py`.
"""
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "projets/sailingmore/site"
CIBLE = "sm-contenu"
TEXTES = {"fr": "Aller au contenu", "en": "Skip to content", "de": "Zum Inhalt springen",
          "it": "Vai al contenuto", "es": "Saltar al contenido", "pt": "Saltar para o conteúdo"}

# Aucune couleur neuve : l'anneau prend le bleu D5, ou la couleur du texte sur une page d'avant D5.
CSS = (".evitement{position:absolute;left:-999em;top:0;z-index:1000;background:#0b0b0c;color:#ffffff;"
       "padding:.7rem 1rem;font:650 14px/1.4 ui-sans-serif,system-ui,Arial,sans-serif;text-decoration:none}"
       "html .evitement:focus{left:.5rem;top:.5rem;color:#ffffff}"
       "html :focus-visible{outline:2px solid currentColor;outline-offset:2px}"
       "html[data-peau] :focus-visible{outline-color:#1c46ff}"
       f"#{CIBLE}:focus{{outline:none}}"
       # WCAG 2.5.8 : les rangées de liens et les commandes ; les points de carte (positionnés) sont exclus.
       "html .nav a:where(:not([hidden])),html .pied a:where(:not([hidden])),html .liens-sobres a:where(:not([hidden]))"
       "{display:inline-flex;align-items:center;min-height:24px;min-width:24px}"
       "html select,html summary,html .pl-langues button,html .cookies button{min-height:24px}"
       # Contraste : le bandeau d'avant D5 (blanc sur rouge, 4,28:1) prend les valeurs que le socle D5 lui donne.
       "html .avis-construction{background:#f4f5f7;color:#0b0b0c}")

_STYLE = re.compile(r"<!--a11y-css--><style>.*?</style>", re.S)
_LIEN = re.compile(r"<!--a11y-lien-->.*?<!--a11y-fin-->", re.S)
_ANCRE = re.compile(r'<span id="sm-contenu" tabindex="-1"></span>')
_ATTRS = re.compile(r' data-a11y="cible" id="sm-contenu" tabindex="-1"| data-a11y="focus" tabindex="-1"')
_NIVEAU = re.compile(r' aria-level="\d" data-a11y="niveau"')
# Scripts, styles, gabarits et commentaires : on n'y cherche jamais de balise.
_OPAQUE = re.compile(r"<!--.*?-->|<(script|style|template|noscript|svg)\b.*?</\1\s*>", re.S | re.I)


def _masque(html: str) -> str:
    """Même longueur, contenu opaque blanchi : les positions restent celles de l'original."""
    return _OPAQUE.sub(lambda m: " " * len(m[0]), html)


def _titres(html: str) -> str:
    """Un titre qui saute un rang reçoit `aria-level` : la balise et son dessin ne bougent pas."""
    pile, poses = [], []                      # pile de (rang écrit, rang annoncé)
    for m in re.finditer(r"<h([1-6])\b([^>]*)>", _masque(html), re.I):
        rang = int(m[1])
        while pile and pile[-1][0] >= rang:
            pile.pop()
        annonce = min(rang, pile[-1][1] + 1) if pile else rang
        pile.append((rang, annonce))
        if annonce != rang and "aria-level" not in m[2]:
            poses.append((m.start() + 3, annonce))
    for pos, niveau in reversed(poses):
        html = html[:pos] + f' aria-level="{niveau}" data-a11y="niveau"' + html[pos:]
    return html


def _cible(html: str):
    """Pose la cible du lien d'évitement : <main>, sinon le bloc de page, sinon devant le premier <h1>."""
    vu = _masque(html)
    for motif in (r"<main\b[^>]*>", r'<div\b[^>]*class=["\'](?:page|enveloppe)(?:\s[^"\']*)?["\'][^>]*>',
                  r"<h1\b[^>]*>"):
        m = re.search(motif, vu, re.I)
        if not m:
            continue
        balise = html[m.start():m.end()]
        if motif.startswith("<h1"):
            return html[:m.start()] + f'<span id="{CIBLE}" tabindex="-1"></span>' + html[m.start():], CIBLE
        nom = re.match(r"<\w+", balise)[0]
        deja = re.search(r'\sid=["\']([^"\']+)["\']', balise)
        if deja:
            if "tabindex" not in balise:
                balise = nom + ' data-a11y="focus" tabindex="-1"' + balise[len(nom):]
            ident = deja[1]
        else:
            balise = f'{nom} data-a11y="cible" id="{CIBLE}" tabindex="-1"' + balise[len(nom):]
            ident = CIBLE
        return html[:m.start()] + balise + html[m.end():], ident
    return html, None


def habiller(html: str) -> str:
    for motif in (_STYLE, _LIEN, _ANCRE, _ATTRS, _NIVEAU):
        html = motif.sub("", html)
    vu = _masque(html)
    tete, corps = re.search(r"</head>", vu, re.I), re.search(r"<body\b[^>]*>", vu, re.I)
    if not tete or not corps or re.search(r'http-equiv=["\']refresh', html[:tete.start()], re.I):
        return html                            # fragment ou redirection : rien à habiller
    html = html[:tete.start()] + f"<!--a11y-css--><style>{CSS}</style>" + html[tete.start():]
    html = _titres(html)
    lang = re.search(r'<html\b[^>]*\slang=["\']([a-zA-Z]+)', html)
    lang = lang[1].lower() if lang else "fr"
    if lang not in TEXTES:                     # pl, bzh : aucun texte écrit dans ces langues
        return html
    html, ident = _cible(html)
    if not ident:
        return html
    # Les pages qui changent de langue sur place : le lien suit `<html lang>`.
    table = ",".join(f'{k}:"{v}"' for k, v in TEXTES.items())
    lien = (f'<!--a11y-lien--><a class="evitement" href="#{ident}">{TEXTES[lang]}</a>'
            f'<script>(function(){{var T={{{table}}},a=document.querySelector("a.evitement"),r=document.documentElement;'
            'new MutationObserver(function(){var t=T[r.lang.slice(0,2)];if(t)a.textContent=t})'
            '.observe(r,{attributes:true,attributeFilter:["lang"]})})()</script><!--a11y-fin-->')
    corps = re.search(r"<body\b[^>]*>", _masque(html), re.I)
    return html[:corps.end()] + lien + html[corps.end():]


def passer(site: Path = SITE) -> dict:
    vues = touchees = 0
    for f in sorted(Path(site).rglob("*.html")):
        avant = f.read_text(encoding="utf-8")
        apres = habiller(avant)
        vues += 1
        if apres != avant:
            f.write_text(apres, encoding="utf-8")
            touchees += 1
    return {"vues": vues, "touchees": touchees}


if __name__ == "__main__":
    print(passer(Path(sys.argv[1]) if len(sys.argv) > 1 else SITE))

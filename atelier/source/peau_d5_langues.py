#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""La famille `langues` au design D5 (tâche 86 de la liste de reprise) : les pages `/en/ /de/ /es/ /it/ /pt/`.

Ces fichiers sont des copies de la page française (tâche 70), qui ne sont plus réécrites depuis la tâche 75
mais restent servies. Cette passe est leur seul habilleur. Appelée par `accueil_site.sortir_le_site` après
les passes des familles françaises. Aucun texte n'est écrit ni traduit ici.

Deux cas, décidés page par page d'après la page française :

1. la française est en D5 : la copie reprend son parti, c'est-à-dire son corps et sa peau. Le <head> de
   référencement de la copie (titre, description, canonical, hreflang, JSON-LD, robots, og) ne bouge pas ;
2. la française n'est pas encore en D5 : la copie garde contenu et mise en page ; seule la peau change
   (couleurs et pile de caractères du socle, barre et pied D5). Elle passera au cas 1 toute seule dès que
   sa famille française portera le repère.

Idempotente.

    python3 scripts/peau_d5_langues.py [dossier]
"""
from __future__ import annotations

import posixpath
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tete_page  # noqa: E402
from peau_d5_cours import _ANCIENNES, _BARRE, _COPY, _MER, _MER_HAUT, _SCRIPT_MENU, _SPRITE, _racine_css  # noqa: E402
from peau_d5_divers import _sans_commandes  # noqa: E402

LANGUES = ("en", "de", "es", "it", "pt")

_HEAD = re.compile(r"<head\b[^>]*>(.*?)</head>", re.S | re.I)
_BODY = re.compile(r"<body\b[^>]*>.*</body>", re.S | re.I)
_STYLE = re.compile(r"(<style\b[^>]*>)(.*?)(</style>)", re.S | re.I)
_STYLE_ENTIER = re.compile(r"<style\b[^>]*>.*?</style>[ \t]*\n?", re.S | re.I)
_SCRIPT_TETE = re.compile(r"<script\b(?![^>]*ld\+json)[^>]*>.*?</script>[ \t]*\n?", re.S | re.I)
_DETECTEUR = re.compile(r"<!--langue-debut-->.*?<!--langue-fin-->", re.S)
_THEME = re.compile(r'<meta name="(?:theme-color|sm-peau)"[^>]*>')
_REFRESH = re.compile(r'<meta[^>]+http-equiv="refresh"[^>]*>', re.I)
_BLOC_SCRIPT = re.compile(r"(<script\b[^>]*>.*?</script>)", re.S | re.I)
_ATTRIBUT = re.compile(r'(\s(?:href|src|action|poster|data-src)=)(\\?")([^"\\]*)(\\?")')
# Chemins relatifs écrits en dur dans les scripts des pages françaises : sous `/xx/` ils ne mènent nulle part.
_EN_SCRIPT = re.compile(r"""(["'`])(drapeaux/|lexique/|cours\.html|stages\.html\?q=|confidentialite\.html)""")


# Liens fabriqués par le script du lexique (fiche de bateau, leçon) : rendus absolus à l'exécution.
_LIEN_CALCULE = (("""href="' + esc(x.fiche)""", """href="' + esc(x.fiche.replace(/^(?![/]|https?:)/, '/'))"""),
                 ("""href="' + lecon +""", """href="' + lecon.replace(/^(?![/]|https?:)/, '/') +"""))


# ------------------------------------------------------------------ cas 1 : la française est en D5

def _absolus(html: str, dossier: str) -> str:
    """Liens relatifs de la page française, résolus depuis SON dossier, écrits depuis la racine."""
    def lien(m):
        v = m[3]
        if not v or re.match(r"(?:[a-z][a-z0-9+.-]*:|/|#|\?|\{|\$|<|'|\+)", v, re.I):
            return m[0]
        chemin, sep, reste = re.match(r"([^?#]*)([?#]?)(.*)", v, re.S).groups()
        absolu = posixpath.normpath(posixpath.join("/", dossier, chemin))
        if (chemin.endswith("/") or chemin in (".", "..")) and absolu != "/":
            absolu += "/"
        return m[1] + m[2] + absolu + sep + reste + m[4]

    morceaux = _BLOC_SCRIPT.split(html)
    for i, m in enumerate(morceaux):
        if not i % 2:
            morceaux[i] = _ATTRIBUT.sub(lien, m)
            continue
        ouvre = m[:m.index(">") + 1]
        corps = m[len(ouvre):]
        ouvre = _ATTRIBUT.sub(lien, ouvre)
        if "application/json" in ouvre:        # fragments HTML traduits, posés par script
            corps = _ATTRIBUT.sub(lien, corps)
        elif "ld+json" not in ouvre:
            corps = _EN_SCRIPT.sub(lambda x: x[1] + "/" + x[2], corps)
            for ancien, neuf in _LIEN_CALCULE:
                corps = corps.replace(ancien, neuf)
        morceaux[i] = ouvre + corps
    return "".join(morceaux)


def depuis_francais(copie: str, francais: str, chemin: str, langue: str) -> str:
    """La copie `/langue/chemin` refaite sur la page française D5, sa tête de référencement gardée."""
    P = tete_page.peau()
    tete = _HEAD.search(copie)[1]
    tete = _THEME.sub("", _SCRIPT_TETE.sub("", _STYLE_ENTIER.sub("", _DETECTEUR.sub("", _REFRESH.sub("", tete)))))
    tete = re.sub(r"\n(?:[ \t]*\n)+", "\n", tete).strip("\n")
    source = _HEAD.search(francais)[1]
    detecteur = _DETECTEUR.search(source)
    reste = _DETECTEUR.sub("", source)
    scripts = "".join(s.strip() for s in _SCRIPT_TETE.findall(reste))
    styles = "".join(s.strip() for s in _STYLE_ENTIER.findall(reste))
    refresh = "".join(_REFRESH.findall(source))
    peau = (f'{P.MARQUE_D5}<meta name="theme-color" content="{P.VALEURS["blanc"]}">'
            + _absolus(refresh, posixpath.dirname(chemin)))
    ajout = (detecteur[0] if detecteur else "")
    nouvelle = f"<head>{ajout}\n{tete}\n{peau}\n{scripts}{_absolus(styles, posixpath.dirname(chemin))}\n</head>"
    corps = _absolus(_BODY.search(francais)[0], posixpath.dirname(chemin))
    debut = (f'<!doctype html>\n<!-- © 2026 Sailing More — tous droits réservés. All rights reserved. -->\n'
             f'<html lang="{langue}" data-sm-page-langue="{langue}" {P.REPERE}>\n')
    return f"{debut}{nouvelle}\n{corps}\n</html>\n"


# ------------------------------------------------------------------ cas 2 : la peau seule

_COULEUR = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^()]*\)|(?<![-\w])(?:white|black)(?![-\w])")
# rôle d'une variable de l'ancienne peau, d'après son nom : valeur D5 du socle
_ROLES = {"fond": "blanc", "panneau": "blanc", "carte": "bande", "eau": "bande", "ambre": "bande",
          "trait": "filet", "ivoire": "encre", "creme": "encre", "encre": "encre", "gris": "etiquette",
          "doux": "etiquette", "teinte": "etiquette", "accent": "encre", "acc": "encre", "rouge": "encre",
          "bleu": "bleu", "teal": "encre"}
_PLEINES = ("ivoire", "creme", "encre", "accent", "acc", "rouge", "bleu", "teal")


def _rvb(c: str):
    c = c.lower()
    if c in ("white", "black"):
        v = 255 if c == "white" else 0
        return v, v, v, 1.0
    if c.startswith("#"):
        h = c[1:]
        if len(h) in (3, 4):
            h = "".join(x * 2 for x in h)
        if len(h) not in (6, 8):
            return None
        return int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
    n = re.findall(r"[\d.]+%?", c)
    if len(n) < 3:
        return None
    r, v, b = (float(x.rstrip("%")) for x in n[:3])
    a = 1.0 if len(n) < 4 else float(n[3].rstrip("%")) / (100 if n[3].endswith("%") else 1)
    return r, v, b, a


def _vif(r, v, b) -> bool:
    return max(r, v, b) - min(r, v, b) > 90 and max(r, v, b) > 150


def _fond(c: str) -> str:
    x = _rvb(c)
    if x is None or x[3] == 0:
        return "transparent"
    r, v, b, a = x
    if a < 0.5:
        return "bande"
    if _vif(r, v, b):
        return "encre"
    return "blanc" if min(r, v, b) > 250 else "bande"


def _texte(c: str) -> str:
    x = _rvb(c)
    if x is None:
        return "encre"
    r, v, b, _ = x
    if _vif(r, v, b):
        return "encre"
    lum = (0.2126 * r + 0.7152 * v + 0.0722 * b) / 255
    return "encre" if lum > 0.8 or lum < 0.2 else "texte" if lum < 0.35 else "etiquette"


def _declarations(bloc: str, selecteur: str) -> tuple[str, bool]:
    """Un bloc de déclarations aux valeurs du socle. Rend aussi « fond plein » (texte blanc dessus)."""
    V = tete_page.peau().VALEURS
    famille = re.search(r"body\{[^}]*?font:\s*400 16px/1\.5 ([^;}]+)", tete_page.peau().CSS)[1]
    decls = [d for d in re.split(r";(?![^()]*\))", bloc) if d.strip()]
    plein = False
    for d in decls:
        nom, _, val = d.partition(":")
        if nom.strip().lower() in ("background", "background-color"):
            var = re.search(r"var\(--([\w-]+)", val)
            c = _COULEUR.search(val)
            plein = bool((var and var[1] in _PLEINES) or (not var and c and _fond(c[0]) == "encre"))
    sortie = []
    for d in decls:
        nom, sep, val = d.partition(":")
        n = nom.strip().lower()
        if not sep:
            sortie.append(d)
            continue
        important = " !important" if "!important" in val else ""
        val = val.replace("!important", "").strip()
        if n == "font-family":
            continue
        if n == "font":
            val = re.sub(r"^(.*?\d(?:px|rem|em|%)(?:\s*/\s*[\d.]+(?:px|rem|em|%)?)?|.*?clamp\([^)]*\)(?:/[\d.]+)?)\s+\S.*$",
                         lambda m: f"{m[1]} {famille}", val, flags=re.S)
        elif n in ("box-shadow", "text-shadow"):
            val = "none"
        elif n.startswith("--"):
            role = _ROLES.get(n[2:])
            if role:
                val = V[role]
            elif _COULEUR.search(val):
                val = _COULEUR.sub(lambda m: V[_texte(m[0])], val)
        elif n.startswith("background"):
            if "gradient" in val:
                c = _COULEUR.search(val)
                cible = _fond(c[0]) if c else "bande"
                val = "none" if n == "background-image" or cible == "transparent" else V[cible]
            else:
                val = _COULEUR.sub(lambda m: V.get(_fond(m[0]), "transparent"), val)
        elif n in ("color", "-webkit-text-fill-color"):
            if plein:
                val = V["blanc"]
            elif re.search(r"var\(--(?:fond|panneau|carte)\b", val):
                val = V["encre"]
            else:
                val = _COULEUR.sub(lambda m: V[_texte(m[0])], val)
        elif n.startswith(("border", "outline")):
            val = _COULEUR.sub(lambda m: V["encre" if (x := _rvb(m[0])) and x[3] >= .5 and _vif(*x[:3]) else "filet"], val)
        elif n in ("fill", "stroke", "stop-color", "accent-color", "caret-color", "text-decoration-color",
                   "text-decoration", "column-rule"):
            val = _COULEUR.sub(lambda m: V[_texte(m[0])], val)
        sortie.append(f"{nom}:{val}{important}")
    # un fond plein sans couleur de texte écrite : le texte hérité (encre) y disparaîtrait
    if plein and not any(d.partition(":")[0].strip().lower() == "color" for d in sortie):
        sortie.append(f"color:{V['blanc']}")
    return ";".join(sortie), plein


def _feuille(css: str) -> str:
    """Une feuille de l'ancienne peau : mêmes règles de mise en page, valeurs du socle, ancienne barre retirée."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"@font-face\s*\{[^}]*\}", "", css)

    def regle(m):
        selecteur = m[1].strip()
        if selecteur and all(".entete" in s or ".menu-d" in s for s in selecteur.split(",")):
            return ""
        bloc, plein = _declarations(m[2], selecteur)
        suite = ""
        if plein and "::" not in selecteur and not selecteur.startswith(("@", ":root")) and "%" not in selecteur:
            suite = ",".join(f"{s.strip()} *" for s in selecteur.split(",")) + "{color:inherit}"
        return f"{m[1]}{{{bloc}}}{suite}"

    return re.sub(r"([^{}]*)\{([^{}]*)\}", regle, css)


def peau_seule(html: str) -> str:
    """Une copie dont la famille française n'a pas encore de parti : la peau change, rien d'autre."""
    P = tete_page.peau()
    html = _COPY.sub("", html)
    if P.MARQUE_D5 in html:
        return html
    import site_blocks  # noqa: PLC0415
    html = _sans_commandes(_MER_HAUT.sub("", _MER.sub("", html)))
    html = re.sub(r'<script\b[^>]*src="/?mer-louvoyage\.js[^"]*"[^>]*></script>', "", html)
    morceaux = _BLOC_SCRIPT.split(html)
    for i in range(0, len(morceaux), 2):
        m = _STYLE.sub(lambda s: s[1] + _feuille(s[2]) + s[3], morceaux[i])
        morceaux[i] = re.sub(r'(\sstyle=")([^"]*)(")', lambda s: s[1] + _declarations(s[2], "")[0].replace('"', "'") + s[3], m)
    html = "".join(morceaux)
    html = _SPRITE.sub("", _SCRIPT_MENU.sub("", html)).replace('"#i-voilier"', '"#i-sailboat"')

    def barre(m):
        adresses = {titre: fichier for fichier, titre, _ in site_blocks.MENU_PAGES}
        lg = re.search(r'<div class="lg">.*?</div>', m[0], re.S)
        boutons = re.search(r'<div class="langues" id="langues"[^>]*>.*?</div>', m[0], re.S)
        return P.entete(adresses, (lg[0] if lg else "") + (boutons[0] if boutons else ""),
                        ("stages.html", "<span>Stages de voile</span>"), prefixe="/", actif="")

    html = _BARRE.sub(barre, html, count=1)
    html = _THEME.sub("", html)
    html = re.sub(r"<html\b([^>]*)>", lambda m: f"<html{m[1]} {P.REPERE}>", html, count=1)
    socle = (f'{P.MARQUE_D5}<meta name="theme-color" content="{P.VALEURS["blanc"]}">'
             f'<style id="peau-d5">{_racine_css()}{P.CSS}[hidden]{{display:none!important}}</style>')
    premier = re.search(r"<style\b", html)
    position = premier.start() if premier and premier.start() < html.index("</head>") else html.index("</head>")
    html = html[:position] + socle + html[position:]
    fin = (f'<style id="peau-d5-fin">body{{background:{P.VALEURS["blanc"]};color:{P.VALEURS["encre"]}}}'
           ".entete .nav{order:5;flex:0 0 100%}header.entete{height:auto;flex-wrap:wrap;padding-top:.8rem;padding-bottom:.8rem}"
           # `.marque` est aussi une pastille des pages de stages : la marque de la barre garde sa forme
           ".entete .marque{font-size:17px;font-weight:800;letter-spacing:-.05em;border:0;border-radius:0;padding:0;"
           f"color:{P.VALEURS['encre']}}}"
           "h1,h2{letter-spacing:-.035em}</style>")
    html = html.replace("</head>", fin + "</head>", 1)
    html = re.sub(r"<body\b[^>]*>", lambda m: m[0] + P.SPRITE, html, count=1)
    bas = html.rfind("</body>")
    return html[:bas].rstrip() + "\n" + P.pied("/") + "\n" + html[bas:]


# ------------------------------------------------------------------ la passe

def _propre(html: str) -> str:
    V = tete_page.peau().VALEURS
    for ancienne, nom in _ANCIENNES.items():
        html = re.sub(ancienne, V[nom], html, flags=re.I)
        html = re.sub("%23" + ancienne[1:], "%23" + V[nom][1:], html, flags=re.I)
        html = re.sub(r"(?<![0-9a-f])" + ancienne[1:] + r"(?![0-9a-f])", V[nom][1:], html, flags=re.I)
    html = (html.replace("#0e2338", V["bande"]).replace("#e8eef4;font-size", V["encre"] + ";font-size")
            .replace("rgba(255,255,255,.16)", V["filet"]))
    return html.replace("École de voile en ligne", "Sailing More")


def habiller(copie: str, francais: str, chemin: str, langue: str) -> str:
    """La copie `langue/chemin`. `francais` : la page française du même chemin (vide si elle manque)."""
    P = tete_page.peau()
    if P.REPERE in francais[:600]:
        return _propre(depuis_francais(copie, francais, chemin, langue))
    return _propre(peau_seule(copie))


def pages(site: Path = tete_page.SITE) -> list[str]:
    """Les mêmes motifs que la famille `langues` de `verifie_peau_d5.py`."""
    return sorted(f.relative_to(site).as_posix() for l in LANGUES
                  for motif in ("*.html", "bateaux/*.html") for f in (site / l).glob(motif))


def passer(site: Path = tete_page.SITE) -> dict:
    vues = pages(site)
    touchees = reprises = 0
    for rel in vues:
        langue, chemin = rel.split("/", 1)
        f, source = site / rel, site / chemin
        francais = source.read_text(encoding="utf-8") if source.is_file() else ""
        avant = f.read_text(encoding="utf-8")
        apres = habiller(avant, francais, chemin, langue)
        reprises += tete_page.peau().REPERE in francais[:600]
        if apres != avant:
            f.write_text(apres, encoding="utf-8")
            touchees += 1
    return {"vues": len(vues), "touchees": touchees, "parti_francais_repris": reprises}


if __name__ == "__main__":
    print(passer(Path(sys.argv[1]) if len(sys.argv) > 1 else tete_page.SITE))
